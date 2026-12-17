"""HF probe: records API shape and pass/fail rows; never fails the job."""
from datetime import datetime, timedelta, timezone
import json
import os
import tempfile
import unittest
from unittest.mock import patch

from tools import gambit_hf_media as hf
from tools import gambit_hf_probe as probe

NOW = datetime(2026, 12, 18, 19, 23, tzinfo=timezone.utc)


class ProbeTests(unittest.TestCase):
    def test_success_saves_sample_and_row(self):
        out = tempfile.mkdtemp()
        view = {"named_endpoints": {"/infer": {"parameters": [
            {"parameter_name": n} for n in
            ("prompt", "seed", "randomize_seed", "width", "height", "num_inference_steps")]}}}
        with patch.object(probe, "_view_api", return_value=view), \
             patch.object(hf, "generate", return_value={
                 "ok": True, "reason": "ok", "data": b"\x89PNG" + b"0" * 9000, "kind": "image"}):
            data = probe.probe(probe.load("/nonexistent"), out, now=NOW)
        row = data["runs"][-1]
        self.assertTrue(row["ok"])
        self.assertTrue(os.path.isfile(os.path.join(out, row["sample"])))
        self.assertTrue(data["api"]["flux_schnell"]["parameters_match"])
        self.assertIn(row["prompt_id"], hf.PROMPTS)

    def test_api_mismatch_and_failure_are_recorded_not_raised(self):
        with patch.object(probe, "_view_api", side_effect=TimeoutError()), \
             patch.object(hf, "generate", return_value={"ok": False, "reason": "circuit_open", "data": None}):
            data = probe.probe(probe.load("/nonexistent"), tempfile.mkdtemp(), now=NOW)
        self.assertEqual({"ok": False, "reason": "TimeoutError"},
                         {k: data["api"]["flux_schnell"][k] for k in ("ok", "reason")})
        self.assertFalse(data["runs"][-1]["ok"])

    def test_stop_rule_counts_distinct_days(self):
        day = lambda n, ok: {"day": (NOW + timedelta(days=n)).date().isoformat(), "ok": ok}
        runs = [day(0, True), day(1, False), day(2, True), day(3, False), day(4, False)]
        self.assertEqual({"probe_days": 5, "success_days": 2, "stop_rule_met": True},
                         probe.summarize(runs))
        runs[1]["ok"] = True
        self.assertFalse(probe.summarize(runs)["stop_rule_met"])

    def test_main_always_writes_history_and_exits_zero(self):
        folder = tempfile.mkdtemp()
        path = os.path.join(folder, "ops", "hf_probe.json")
        with patch.object(probe, "probe", side_effect=RuntimeError("boom")):
            self.assertEqual(0, probe.main([path, os.path.join(folder, "samples")]))
        self.assertEqual("RuntimeError", json.load(open(path))["errors"][-1]["reason"])

    def test_workflow_is_separate_and_anonymous(self):
        text = open(".github/workflows/gambit-hf-probe.yml").read()
        self.assertIn("group: gambit-hf-probe", text)
        self.assertNotIn("secrets.", text)
        self.assertIn("gradio_client==2.7.2", text)
        self.assertNotIn("state.json", text)


if __name__ == "__main__":
    unittest.main()
