"""Hugging Face media adapter: allowlisted, anonymous, bounded, never blocking."""
from datetime import datetime, timedelta, timezone
import io
import os
import tempfile
import unittest
from unittest.mock import patch

from tools import gambit_hf_media as hf

NOW = datetime(2026, 12, 17, 15, 0, tzinfo=timezone.utc)


def png_file():
    from PIL import Image
    folder = tempfile.mkdtemp()
    path = os.path.join(folder, "out.png")
    Image.effect_noise((256, 256), 80).convert("RGB").save(path, format="PNG")
    return path


class HFMediaTests(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, {"GITHUB_ACTIONS": "true"})
        env.start()
        self.addCleanup(env.stop)

    def run_generate(self, state, predict, license_name="apache-2.0", prompt="product_still"):
        with patch.object(hf, "_fetch_license", return_value=license_name), \
             patch.object(hf, "_predict", side_effect=predict) as call:
            return hf.generate(state, "flux_schnell", prompt, now=NOW), call

    def test_success_returns_verified_image_and_counts_usage(self):
        state = {}
        result, call = self.run_generate(state, lambda spec, prompt: (png_file(), 7))
        self.assertTrue(result["ok"])
        self.assertTrue(result["data"].startswith(b"\x89PNG"))
        self.assertEqual(1, state["hf_media"]["usage"]["flux_schnell"])
        self.assertEqual(hf.PROMPTS["product_still"], call.call_args.args[1])

    def test_only_fixed_prompts_are_ever_sent(self):
        state = {}
        result, call = self.run_generate(state, None, prompt="Buyer brief: make my logo")
        self.assertEqual("prompt_not_fixed", result["reason"])
        call.assert_not_called()

    def test_unknown_space_is_refused(self):
        result = hf.generate({}, "some_random_space", "product_still", now=NOW)
        self.assertEqual("not_allowlisted", result["reason"])

    def test_refuses_outside_github_actions(self):
        with patch.dict(os.environ, {"GITHUB_ACTIONS": ""}):
            result, call = self.run_generate({}, None)
        self.assertEqual("actions_only", result["reason"])
        call.assert_not_called()

    def test_non_commercial_license_blocks_the_call(self):
        result, call = self.run_generate({}, None, license_name="cc-by-nc-4.0")
        self.assertEqual("license_not_commercial", result["reason"])
        call.assert_not_called()

    def test_failures_open_circuit_and_never_raise(self):
        state = {}
        for _ in range(hf.BREAKER_FAILURES):
            result, _ = self.run_generate(state, TimeoutError("slow"))
            self.assertFalse(result["ok"])
        record = state["hf_media"]["spaces"]["flux_schnell"]
        self.assertTrue(record["open_until"] > NOW.isoformat())
        result, call = self.run_generate(state, None)
        self.assertEqual("circuit_open", result["reason"])
        call.assert_not_called()

    def test_daily_limit_and_reset_next_day(self):
        state = {}
        for _ in range(hf.DAILY_LIMIT_PER_SPACE):
            self.run_generate(state, lambda spec, prompt: (png_file(), 1))
        result, call = self.run_generate(state, None)
        self.assertEqual("daily_limit_space", result["reason"])
        call.assert_not_called()
        ok, reason = hf.available(state, "flux_schnell", now=NOW + timedelta(days=1))
        self.assertTrue(ok, reason)

    def test_invalid_output_counts_as_failure(self):
        bad = os.path.join(tempfile.mkdtemp(), "x.png")
        open(bad, "wb").write(b"not an image" * 1000)
        result, _ = self.run_generate({}, lambda spec, prompt: (bad, 1))
        self.assertFalse(result["ok"])

    def test_unexpected_internal_error_is_contained(self):
        with patch.object(hf, "available", side_effect=RuntimeError("boom")):
            result = hf.generate({}, "flux_schnell", "product_still", now=NOW)
        self.assertEqual("adapter_error_RuntimeError", result["reason"])

    def test_predict_never_forwards_a_token(self):
        seen = {}

        class FakeJob:
            def result(self, timeout):
                seen["timeout"] = timeout
                return ("x", 1)

        class FakeClient:
            def __init__(self, space, **kwargs):
                seen["token"] = os.environ.get("HF_TOKEN")
                seen["kwargs"] = kwargs

            def submit(self, api_name, **kwargs):
                seen["api_name"] = api_name
                return FakeJob()

        import sys, types
        module = types.ModuleType("gradio_client")
        module.Client = FakeClient
        with patch.dict(sys.modules, {"gradio_client": module}), \
             patch.dict(os.environ, {"HF_TOKEN": "secret"}):
            hf._predict(hf.SPACES["flux_schnell"], "p")
        self.assertIsNone(seen["token"])
        self.assertNotIn("hf_token", seen["kwargs"])
        self.assertNotIn("token", seen["kwargs"])
        self.assertEqual(hf.TIMEOUT_SECONDS, seen["timeout"])

    def test_prompts_name_no_people(self):
        for text in hf.PROMPTS.values():
            self.assertNotRegex(text.lower(), r"\b(person|man|woman|face|celebrity|portrait)\b")


if __name__ == "__main__":
    unittest.main()
