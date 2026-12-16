"""Offline tests for Gambit's optional OpenAI inference provider."""
import io
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import tempfile
import unittest
import urllib.error
from unittest.mock import patch

from tools import gambit_openai
from tools import gambit_watch
from tools import gambit_worker as gambit


class FixedNovember30(datetime):
    @classmethod
    def now(cls, tz=None):
        return cls(2026, 11, 30, tzinfo=timezone.utc)


class FixedNovember6(datetime):
    @classmethod
    def now(cls, tz=None):
        return cls(2026, 11, 6, tzinfo=timezone.utc)


class GambitOpenAITests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        slot = patch.object(gambit_openai, "BUDGET_PATH",
                            Path(folder.name) / "openai_budget.json")
        slot.start()
        self.addCleanup(slot.stop)

    def test_all_gambit_workflow_stages_use_sol_by_default(self):
        with patch.dict(os.environ, {
            "GAMBIT_OPENAI_DECISION_MODEL": "gpt-6.1-sol",
            "GAMBIT_OPENAI_TRIAGE_MODEL": "gpt-6.1-sol",
            "GAMBIT_OPENAI_WRITING_MODEL": "gpt-6.1-sol",
            "GAMBIT_OPENAI_MODEL": "gpt-6.1-sol",
        }):
            for schema in (gambit.DECIDE_SCHEMA, gambit.WORK_SCHEMA,
                           gambit.REVIEW_SCHEMA, gambit.BID_NOTE_SCHEMA,
                           gambit.RESEARCH_PLAN_SCHEMA, gambit.REPLY_SCHEMA,
                           gambit.SITE_SPEC_SCHEMA):
                with self.subTest(properties=set(schema["properties"])):
                    self.assertEqual(gambit_openai.choose_model(schema, fast=True),
                                     "gpt-6.1-sol")
                    self.assertEqual(gambit_openai.choose_model(schema, fast=False),
                                     "gpt-6.1-sol")

    def test_budget_reserves_before_calls_and_blocks_monthly_overage(self):
        with patch.dict(os.environ, {"GAMBIT_OPENAI_MONTHLY_LIMIT_USD": "0.002"}), \
             patch.object(gambit_openai, "datetime", FixedNovember30):
            first = gambit_openai.reserve_monthly_budget(0.0012)
            self.assertEqual(first["call_count"], 1)
            self.assertEqual(first["reserved_micro_usd"], 1200)
            with self.assertRaisesRegex(RuntimeError, "openai_monthly_budget_exhausted"):
                gambit_openai.reserve_monthly_budget(0.0012)
            persisted = json.loads(gambit_openai.BUDGET_PATH.read_text())
            self.assertEqual(persisted["call_count"], 1)
            self.assertEqual(persisted["reserved_micro_usd"], 1200)
            self.assertNotIn("OPENAI_API_KEY", str(persisted))

    def test_budget_rejects_limit_above_forty_and_resets_each_utc_month(self):
        with patch.dict(os.environ, {"GAMBIT_OPENAI_MONTHLY_LIMIT_USD": "41"}):
            with self.assertRaisesRegex(ValueError, "openai_monthly_budget_invalid"):
                gambit_openai.reserve_monthly_budget(0.01)
        gambit_openai.BUDGET_PATH.write_text(
            json.dumps({"month":"2020-02", "reserved_micro_usd":19000000,
                        "call_count":500}))
        with patch.dict(os.environ, {"GAMBIT_OPENAI_MONTHLY_LIMIT_USD": "20.00"}), \
             patch.object(gambit_openai, "datetime", FixedNovember30):
            updated = gambit_openai.reserve_monthly_budget(0.005)
        self.assertEqual(updated["call_count"], 1)
        self.assertEqual(updated["reserved_micro_usd"], 5000)

    def test_daily_pace_guard_rejects_large_reservation_without_mutating_ledger(self):
        with patch.dict(os.environ, {"GAMBIT_OPENAI_MONTHLY_LIMIT_USD": "20"}), \
             patch.object(gambit_openai.calendar, "monthrange", return_value=(0, 1000)):
            with self.assertRaisesRegex(RuntimeError, "openai_daily_pace_exceeded"):
                gambit_openai.reserve_monthly_budget(19.0)
            self.assertFalse(gambit_openai.BUDGET_PATH.exists())

    def test_g1_existing_reservations_do_not_freeze_november_6(self):
        self._seed_november_ledger(9_271_680)
        with patch.object(gambit_openai, "datetime", FixedNovember6):
            updated = gambit_openai.reserve_monthly_budget(0.05)
        self.assertEqual(updated["reserved_micro_usd"], 9_321_680)
        self.assertEqual(updated["day_start_micro_usd"], 9_271_680)
        self.assertEqual(updated["pace_day"], "2026-11-06")

    def test_g1_refuses_spend_after_daily_remaining_budget_share(self):
        self._seed_november_ledger(9_701_680, day_start=9_271_680)
        with patch.dict(os.environ, {"GAMBIT_OPENAI_MONTHLY_LIMIT_USD": "20"}), \
             patch.object(gambit_openai, "datetime", FixedNovember6):
            with self.assertRaisesRegex(RuntimeError, "openai_daily_pace_exceeded"):
                gambit_openai.reserve_monthly_budget(0.05)

    def test_fresh_priority_can_use_daily_headroom_without_breaking_absolute_cap(self):
        class November10(datetime):
            @classmethod
            def now(cls, tz=None):
                return cls(2026, 11, 10, tzinfo=timezone.utc)
        self._seed_november_ledger(11_989_942)
        ledger = json.loads(gambit_openai.BUDGET_PATH.read_text())
        ledger.update(pace_day="2026-11-10", day_start_micro_usd=10_789_942)
        gambit_openai.BUDGET_PATH.write_text(json.dumps(ledger))
        with patch.dict(os.environ, {"GAMBIT_OPENAI_MONTHLY_LIMIT_USD": "38"}), \
             patch.object(gambit_openai, "datetime", November10):
            updated = gambit_openai.reserve_monthly_budget(0.10, priority=True)
            self.assertEqual(updated["reserved_micro_usd"], 12_089_942)
            with self.assertRaisesRegex(RuntimeError, "openai_daily_pace_exceeded"):
                gambit_openai.reserve_monthly_budget(0.31, priority=True)

    def test_b1_november_tenth_new_guard_allows_small_reservation(self):
        class November10(datetime):
            @classmethod
            def now(cls, tz=None):
                return cls(2026, 11, 10, tzinfo=timezone.utc)
        self._seed_november_ledger(10_789_942)
        with patch.dict(os.environ, {"GAMBIT_OPENAI_MONTHLY_LIMIT_USD": "38"}), \
             patch.object(gambit_openai, "datetime", November10):
            updated = gambit_openai.reserve_monthly_budget(0.05)
        self.assertEqual(updated["reserved_micro_usd"], 10_839_942)

    def test_b1_daily_ceiling_stops_after_one_dollar_thirty(self):
        class November10(datetime):
            @classmethod
            def now(cls, tz=None):
                return cls(2026, 11, 10, tzinfo=timezone.utc)
        self._seed_november_ledger(12_089_942)
        ledger = json.loads(gambit_openai.BUDGET_PATH.read_text())
        ledger.update(pace_day="2026-11-10", day_start_micro_usd=10_789_942)
        gambit_openai.BUDGET_PATH.write_text(json.dumps(ledger))
        with patch.dict(os.environ, {"GAMBIT_OPENAI_MONTHLY_LIMIT_USD": "38"}), \
             patch.object(gambit_openai, "datetime", November10):
            with self.assertRaisesRegex(RuntimeError, "openai_daily_pace_exceeded"):
                gambit_openai.reserve_monthly_budget(0.15)

    def test_fresh_priority_can_use_absolute_daily_ceiling(self):
        class November10(datetime):
            @classmethod
            def now(cls, tz=None):
                return cls(2026, 11, 10, tzinfo=timezone.utc)
        self._seed_november_ledger(12_089_942)
        ledger = json.loads(gambit_openai.BUDGET_PATH.read_text())
        ledger.update(pace_day="2026-11-10", day_start_micro_usd=10_789_942)
        gambit_openai.BUDGET_PATH.write_text(json.dumps(ledger))
        with patch.dict(os.environ, {"GAMBIT_OPENAI_MONTHLY_LIMIT_USD": "38"}), \
             patch.object(gambit_openai, "datetime", November10):
            updated = gambit_openai.reserve_monthly_budget(0.05, priority=True)
        self.assertEqual(updated["reserved_micro_usd"], 12_139_942)

    def test_b1_monthly_guard_refuses_reservation_above_38(self):
        self._seed_november_ledger(37_950_000)
        with patch.dict(os.environ, {"GAMBIT_OPENAI_MONTHLY_LIMIT_USD": "38"}):
            with self.assertRaisesRegex(RuntimeError, "openai_monthly_budget_exhausted"):
                gambit_openai.reserve_monthly_budget(0.1)

    def test_g1_hard_monthly_limit_wins_on_november_30(self):
        self._seed_november_ledger(19_900_000)
        with patch.dict(os.environ, {"GAMBIT_OPENAI_MONTHLY_LIMIT_USD": "20"}), \
             patch.object(gambit_openai, "datetime", FixedNovember30):
            with self.assertRaisesRegex(RuntimeError, "openai_monthly_budget_exhausted"):
                gambit_openai.reserve_monthly_budget(0.20)

    def _seed_november_ledger(self, reserved, day_start=None):
        ledger = {"month": "2026-11", "reserved_micro_usd": reserved, "call_count": 231}
        if day_start is not None:
            ledger.update(pace_day="2026-11-06", day_start_micro_usd=day_start)
        gambit_openai.BUDGET_PATH.write_text(json.dumps(ledger))

    def test_free_market_checks_cannot_reserve_openai_budget(self):
        with patch.dict(os.environ, {"OPENAI_API_KEY": "",
                                     "GAMBIT_INFERENCE_PROVIDER": "auto"}):
            self.assertEqual(gambit_openai.provider(), "ollama")
            self.assertFalse(gambit_openai.BUDGET_PATH.exists())

    def test_default_remains_free_without_api_credential(self):
        with patch.dict(os.environ, {"OPENAI_API_KEY": "",
                                     "GAMBIT_INFERENCE_PROVIDER": "auto"}):
            self.assertEqual(gambit_openai.provider(), "ollama")
        with patch.dict(os.environ, {"OPENAI_API_KEY": "mock-test-token",
                                     "GAMBIT_INFERENCE_PROVIDER": "auto"}):
            self.assertEqual(gambit_openai.provider(), "openai")
        with patch.dict(os.environ, {"OPENAI_API_KEY": "",
                                     "GAMBIT_INFERENCE_PROVIDER": "openai"}):
            with self.assertRaisesRegex(RuntimeError, "openai_key_not_configured"):
                gambit_openai.provider()

    def test_older_gpt_models_are_selectable_with_verified_price_bounds(self):
        for model, expected in {
            "gpt-5.4-mini": (0.75, 4.50),
            "gpt-5.4": (2.50, 15.00),
            "gpt-5.5": (5.00, 30.00),
            "gpt-5.6-terra": (2.00, 12.00),
            "gpt-5.6-sol": (5.00, 30.00),
        }.items():
            with self.subTest(model=model):
                self.assertEqual(gambit_openai._MODEL_PRICES[model], expected)
                cost = gambit_openai.estimate_max_cost_usd(
                    "Research and produce a proposal", {"buyer": "demo"},
                    gambit.REVIEW_SCHEMA, 500, model)
                self.assertGreater(cost, 0)

    def test_legacy_model_configuration_does_not_override_prepaid_key_gate(self):
        env = {"GAMBIT_INFERENCE_PROVIDER": "auto",
               "GAMBIT_OPENAI_DECISION_MODEL": "gpt-5.4",
               "GAMBIT_OPENAI_WRITING_MODEL": "gpt-5.4-mini",
               "OPENAI_API_KEY": ""}
        with patch.dict(os.environ, env):
            self.assertEqual(gambit_openai.provider(), "ollama")
            self.assertEqual(gambit_openai.choose_model(gambit.DECIDE_SCHEMA),
                             "gpt-5.4")
            self.assertEqual(gambit_openai.choose_model(gambit.BID_NOTE_SCHEMA),
                             "gpt-5.4-mini")

    def test_only_explicit_supported_providers_are_allowed(self):
        with patch.dict(os.environ, {"GAMBIT_INFERENCE_PROVIDER": "invalid"},
                        clear=False):
            with self.assertRaisesRegex(ValueError, "unsupported_inference_provider"):
                gambit_openai.provider()

    def test_strict_schema_handles_optional_fields_and_nested_array_objects(self):
        schema = gambit_openai.strict_schema(gambit.SITE_SPEC_SCHEMA)
        self.assertFalse(schema["additionalProperties"])
        self.assertIn("pages", schema["required"])
        self.assertEqual(schema["properties"]["pages"]["type"], ["array", "null"])
        self.assertNotIn("maxItems", schema["properties"]["pages"])
        nested = schema["properties"]["pages"]["items"]
        self.assertFalse(nested["additionalProperties"])
        self.assertEqual(nested["required"], ["slug", "nav_label", "headline", "intro", "sections"])

    def test_openai_json_schema_call_and_no_local_model_install(self):
        response = io.BytesIO(json.dumps({
            "choices": [{"finish_reason": "stop", "message": {
                "content": '{"decision":"pass","reason":"Unsupported","note":"","question":"","payout_cents":0,"sample_source_url":null}'
            }}]
        }).encode())
        env = {"GAMBIT_INFERENCE_PROVIDER": "openai",
               "OPENAI_API_KEY": "local-test-token",
               "GAMBIT_OPENAI_DECISION_MODEL": "gpt-6.1-sol",
               "GAMBIT_OPENAI_MAX_ESTIMATED_CALL_USD": "0.08"}
        with patch.dict(os.environ, env), \
             patch.object(gambit_openai.urllib.request, "urlopen", return_value=response) as http, \
             patch.object(gambit_watch, "command") as command:
            gambit_watch.prepare_models()
            answer = gambit.infer(gambit.DECIDE_SCHEMA, "Assess buyer work",
                                  {"title": "A limited summary"}, fast=True)
        command.assert_not_called()
        self.assertEqual(answer["decision"], "pass")
        req = http.call_args.args[0]
        self.assertEqual(req.full_url, gambit_openai.ENDPOINT)
        self.assertIn("Bearer local-test-token", req.get_header("Authorization"))
        payload = json.loads(req.data)
        self.assertEqual(payload["model"], "gpt-6.1-sol")
        self.assertEqual(payload["response_format"]["type"], "json_schema")
        self.assertTrue(payload["response_format"]["json_schema"]["strict"])
        self.assertEqual(payload["response_format"]["json_schema"]["schema"]["required"],
                         list(gambit.DECIDE_SCHEMA["properties"]))
        self.assertEqual(payload["reasoning_effort"], "medium")

    def test_empty_key_cannot_make_paid_call(self):
        with patch.dict(os.environ, {"OPENAI_API_KEY": ""}), \
             patch.object(gambit_openai.urllib.request, "urlopen") as http:
            with self.assertRaisesRegex(RuntimeError, "openai_key_not_configured"):
                gambit_openai.infer(gambit.REVIEW_SCHEMA, "Return JSON", {})
        http.assert_not_called()

    def test_cost_ceiling_prevents_oversized_request_before_network(self):
        env = {"OPENAI_API_KEY": "local-test-token",
               "GAMBIT_OPENAI_MAX_ESTIMATED_CALL_USD": "0.001"}
        with patch.dict(os.environ, env), \
             patch.object(gambit_openai.urllib.request, "urlopen") as http:
            with self.assertRaisesRegex(RuntimeError, "openai_call_cost_ceiling_exceeded"):
                gambit_openai.infer(gambit.DECIDE_SCHEMA, "Assess", {"text": "x" * 8000},
                                    num_predict=1000)
        http.assert_not_called()

    def test_refusal_and_truncated_outputs_fail_closed(self):
        variants = [
            {"choices": [{"finish_reason": "length", "message": {"content": "{}"}}]},
            {"choices": [{"finish_reason": "stop", "message": {"refusal": "No"}}]},
            {"choices": [{"finish_reason": "stop", "message": {"content": "not json"}}]},
        ]
        with patch.dict(os.environ, {"OPENAI_API_KEY": "local-test-token"}):
            for bad in variants:
                with self.subTest(bad=bad), \
                     patch.object(gambit_openai.urllib.request, "urlopen",
                                  side_effect=lambda *a, bad=bad, **k: io.BytesIO(
                                      json.dumps(bad).encode())) as http:
                    with self.assertRaises(RuntimeError):
                        gambit_openai.infer(gambit.REVIEW_SCHEMA, "Return JSON", {})
                    self.assertLessEqual(http.call_count, 2)

    def test_length_truncation_retries_once_with_doubled_completion_room(self):
        replies = iter([
            {"choices": [{"finish_reason": "length", "message": {"content": ""}}]},
            {"choices": [{"finish_reason": "stop", "message": {"content": '{"ok": true}'}}]},
        ])
        with patch.dict(os.environ, {"OPENAI_API_KEY": "local-test-token",
                                     "GAMBIT_OPENAI_MAX_ESTIMATED_CALL_USD": "0.08"}), \
             patch.object(gambit_openai.urllib.request, "urlopen",
                          side_effect=lambda *a, **k: io.BytesIO(
                              json.dumps(next(replies)).encode())) as http:
            answer = gambit_openai.infer(gambit.DECIDE_SCHEMA, "Assess", {"title": "t"},
                                         num_predict=1500, fast=True)
        self.assertEqual(answer, {"ok": True})
        self.assertEqual(http.call_count, 2)
        first, second = (json.loads(call.args[0].data) for call in http.call_args_list)
        self.assertEqual(first["max_completion_tokens"], 2900)
        self.assertEqual(second["max_completion_tokens"], 5800)

    def test_length_truncation_is_not_retried_past_the_call_cost_ceiling(self):
        reply = {"choices": [{"finish_reason": "length", "message": {"content": ""}}]}
        first_bound = gambit_openai.estimate_max_cost_usd(
            "Assess Respond as JSON matching the schema.", {"title": "t"},
            gambit_openai.strict_schema(gambit.DECIDE_SCHEMA), 2900,
            gambit_openai.choose_model(gambit.DECIDE_SCHEMA, fast=True))
        with patch.dict(os.environ, {"OPENAI_API_KEY": "local-test-token",
                                     "GAMBIT_OPENAI_MAX_ESTIMATED_CALL_USD":
                                         "%.6f" % (first_bound * 1.2)}), \
             patch.object(gambit_openai.urllib.request, "urlopen",
                          side_effect=lambda *a, **k: io.BytesIO(
                              json.dumps(reply).encode())) as http:
            with self.assertRaisesRegex(RuntimeError, "openai_incomplete_output"):
                gambit_openai.infer(gambit.DECIDE_SCHEMA, "Assess", {"title": "t"},
                                    num_predict=1500, fast=True)
        self.assertEqual(http.call_count, 1)

    def test_transport_error_never_logs_secret_or_buyer_context(self):
        error = urllib.error.HTTPError(gambit_openai.ENDPOINT, 429,
                                      "Rate limit", {}, io.BytesIO(b"hidden secret"))
        env = {"OPENAI_API_KEY": "local-test-token", "GAMBIT_INFERENCE_PROVIDER": "openai"}
        with patch.dict(os.environ, env), \
             patch.object(gambit_openai.urllib.request, "urlopen", side_effect=error):
            with self.assertRaisesRegex(RuntimeError, "^openai_http_429$") as caught:
                gambit.infer(gambit.REVIEW_SCHEMA, "Buyer confidential", {"secret": "private"})
            self.assertNotIn("private", str(caught.exception))
            self.assertNotIn("local-test-token", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
