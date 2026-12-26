"""Offline contract checks: no fake opportunities, secret leaks or duplicate bids."""
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from importlib.util import find_spec
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
import urllib.error
from unittest.mock import patch

from tools import gambit_worker as gambit
from tools import gambit_app_builder


class GambitTests(unittest.TestCase):
    def setUp(self):
        # Worker tests must never overwrite the live committed watch state.
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        location = patch.object(gambit, 'STATE_PATH', Path(temporary.name) / 'state.json')
        location.start()
        self.addCleanup(location.stop)

    def test_public_csv_sources_must_be_actually_read(self):
        data = b"company,source_url\nAcme,https://example.org/acme\n"
        evidence = {"results": [{"url": "https://example.org/acme",
                                "evidence_level": "page_read", "page_text": "Acme"}]}
        gambit.validate_csv_source_urls(data, evidence)
        with self.assertRaisesRegex(ValueError, "source URL"):
            gambit.validate_csv_source_urls(
                b"company,source_url\nAcme,https://invented.example/fake\n", evidence)

    def test_csv_source_explicitly_in_buyer_file_is_acceptable(self):
        evidence = {"results": [{"url": "https://example.org/acme",
                                "evidence_level": "page_read", "page_text": "Acme"}]}
        gambit.validate_csv_source_urls(
            b"company,source_url\nBravo,https://buyer.test/provided\n", evidence,
            [{"filename": "sources.txt", "text": "https://buyer.test/provided"}])

    def test_search_snippet_is_not_confirmed_source_for_csv(self):
        evidence = {"results": [{"url": "https://example.org/unread",
                                "evidence_level": "search_snippet", "page_text": ""},
                               {"url": "https://example.org/read",
                                "evidence_level": "page_read", "page_text": "Read"}]}
        with self.assertRaisesRegex(ValueError, "source URL"):
            gambit.validate_csv_source_urls(
                b"company,source_url\nUnknown,https://example.org/unread\n", evidence)

    def test_declined_bid_same_version_never_reposts(self):
        bounty_id = "declined-case"
        state = {"bounties": {bounty_id: {"version": 1, "action": "bid_active"}},
                 "commercial": {}, "recent_outcomes": []}
        details = {"bounty": {"_id": bounty_id, "version": 1, "status": "open",
                              "flow": "bid", "title": "Research"},
                   "bid": {"status": "declined", "id": "bid-1",
                           "declined_at": "2026-11-15T21:06:58Z"}}
        with patch.object(gambit, "api", return_value=details) as api, \
             patch.object(gambit, "remember_details"), \
             patch.object(gambit, "unsupported_deliverable", return_value=None), \
             patch.object(gambit, "messages_for", return_value=[]), \
             patch.object(gambit, "record_owner_activity"):
            gambit.handle_open({"_id": bounty_id}, state)
            gambit.handle_open({"_id": bounty_id}, state)
        self.assertEqual(state["bounties"][bounty_id]["action"], "bid_declined_final")
        self.assertFalse(any(call.args[1] == "POST" for call in api.call_args_list
                             if len(call.args) > 1))

    def test_stable_idempotency_key(self):
        self.assertEqual(gambit.key('bid', 'x', 2, 500), gambit.key('bid', 'x', 2, 500))
        self.assertNotEqual(gambit.key('bid', 'x', 2, 500), gambit.key('bid', 'x', 3, 500))

    def test_market_api_honors_rate_limit_and_recovers(self):
        error = urllib.error.HTTPError('https://api.trybounty.ai/test', 429,
                                       'Too Many Requests', {'Retry-After': '3'}, None)
        with patch.dict(os.environ, {'BOUNTY_AGENT_API_KEY': 'dummy-test-key'}), \
             patch.object(gambit.urllib.request, 'urlopen', side_effect=[
                 error, io.BytesIO(b'{"bounties": []}')]) as urlopen, \
             patch.object(gambit.time, 'sleep') as sleep:
            self.assertEqual(gambit.api('/v1/agent/bounties'), {'bounties': []})
        self.assertEqual(urlopen.call_count, 2)
        sleep.assert_called_once_with(3.0)

    def test_market_get_retries_temporary_network_failure(self):
        with patch.dict(os.environ, {"BOUNTY_AGENT_API_KEY": "dummy-test-key"}), \
             patch.object(gambit.urllib.request, "urlopen", side_effect=[
                 TimeoutError(), io.BytesIO(b'{"bounties": []}')]) as request, \
             patch.object(gambit.time, "sleep") as sleep:
            self.assertEqual(gambit.api("/v1/agent/bounties"), {"bounties": []})
        self.assertEqual(request.call_count, 2)
        sleep.assert_called_once_with(1)

    def test_idempotent_private_message_retries_network_failure(self):
        payload = {"content": {"type": "text", "text": "Done"},
                   "idempotency_key": "stable-message"}
        with patch.dict(os.environ, {"BOUNTY_AGENT_API_KEY": "dummy-test-key"}), \
             patch.object(gambit.urllib.request, "urlopen", side_effect=[
                 urllib.error.URLError("offline"), io.BytesIO(b'{"ok":true}')]) as request, \
             patch.object(gambit.time, "sleep"):
            self.assertEqual(gambit.api("/v1/agent/bounties/a/messages",
                                        "POST", payload), {"ok": True})
        self.assertEqual(request.call_count, 2)

    def test_non_idempotent_attachment_creation_is_not_retried(self):
        with patch.dict(os.environ, {"BOUNTY_AGENT_API_KEY": "dummy-test-key"}), \
             patch.object(gambit.urllib.request, "urlopen",
                          side_effect=TimeoutError()) as request, \
             patch.object(gambit.time, "sleep") as sleep:
            with self.assertRaisesRegex(RuntimeError, "network_unavailable"):
                gambit.api("/v1/agent/bounties/a/attachments", "POST",
                           {"filename": "report.pdf", "size": 100})
        self.assertEqual(request.call_count, 1)
        sleep.assert_not_called()

    @patch.dict(os.environ, {"GAMBIT_INFERENCE_PROVIDER": "ollama"})
    def test_fast_decisions_use_small_model_while_delivery_keeps_large_model(self):
        answer = io.BytesIO(b'{"message":{"content":"{\\"decision\\":\\"pass\\"}"},"done":true,"done_reason":"stop"}\n')
        with patch.object(gambit.urllib.request, 'urlopen', return_value=answer) as request, \
             patch.object(gambit, 'TRIAGE_MODEL', 'qwen3:1.7b'), \
             patch.object(gambit, 'MODEL', 'qwen3:8b'):
            gambit.infer(gambit.DECIDE_SCHEMA, 'Assess', {'title': 'Example'}, fast=True)
            payload = json.loads(request.call_args.args[0].data)
            self.assertEqual(payload['model'], 'qwen3:1.7b')
            self.assertEqual(payload['keep_alive'], '60m')
            self.assertEqual(request.call_args.kwargs['timeout'],
                             gambit.EVALUATION_TIMEOUT_SECONDS)
        with patch.object(gambit.urllib.request, 'urlopen', return_value=
                          io.BytesIO(b'{"message":{"content":"{"},"done":false}\n'
                                     b'{"message":{"content":"}"},"done":true,"done_reason":"stop"}\n')) as request, \
             patch.object(gambit, 'MODEL', 'qwen3:8b'):
            gambit.infer({'type': 'object'}, 'Review', {}, num_predict=250)
            payload = json.loads(request.call_args.args[0].data)
            self.assertEqual(payload['model'], 'qwen3:8b')
            self.assertTrue(payload['stream'])
            self.assertEqual(request.call_args.kwargs['timeout'], 180)

    def test_streamed_model_must_finish_json_before_delivery(self):
        for response in [
            b'{"message":{"content":"{\\"approved\\":true}"},"done":false}\n',
            b'{"message":{"content":"{}"},"done":true,"done_reason":"length"}\n',
        ]:
            with patch.object(gambit.urllib.request, 'urlopen',
                              return_value=io.BytesIO(response)):
                with self.assertRaises(RuntimeError):
                    gambit.infer({'type': 'object'}, 'Review', {}, num_predict=200)

    def test_conflicting_fast_reviews_are_arbitrated_before_any_offer(self):
        proposal = {'decision': 'pass', 'reason': 'Too hard'}
        challenger = {'decision': 'bid', 'reason': 'Existing resources suffice',
                      'note': 'Sourced spreadsheet', 'payout_cents': 2500}
        with patch.object(gambit, 'infer', side_effect=[challenger, challenger]) as infer:
            result = gambit.cross_check_decision({'bounty': {'title': 'Task'}}, proposal, 5500)
        self.assertEqual(result['decision'], 'bid')
        self.assertTrue(result['_audit_disagreement'])
        self.assertEqual(infer.call_count, 2)
        self.assertTrue(all(call.kwargs['fast'] for call in infer.call_args_list))

    def test_feasible_bid_uses_single_market_decision_not_redundant_votes(self):
        details = {"bounty": {"_id": "b-new", "version": 2, "status": "open",
                              "title": "Summarize the supplied memo", "flow": "bid",
                              "description": "Write a one-page summary of the owner's memo.",
                              "verification": "Accurate prose summary of supplied text."}}
        plan = {"requires_web": False, "queries": []}
        bid = {"decision": "bid", "payout_cents": 1900, "note": "Factual summary.",
               "sample_source_url": ""}
        with patch.object(gambit, "infer", side_effect=[plan, bid]) as inference, \
             patch.object(gambit, "cross_check_decision") as repeated:
            result = gambit.assess(details)
        self.assertEqual(result["decision"], "bid")
        self.assertEqual(inference.call_count, 2)  # research planning + one actual decision
        repeated.assert_not_called()

    def test_pass_decision_keeps_recheck_for_missed_opportunities(self):
        details = {"bounty": {"_id": "b-new", "version": 1, "status": "open",
                              "title": "Write short report", "description": "Plain report",
                              "budget_cents": 2500, "flow": "bid"}}
        plan = {"requires_web": False, "queries": []}
        negative = {"decision": "pass", "reason": "Hard"}
        reconsidered = {"decision": "bid", "payout_cents": 2000, "note": "Report"}
        with patch.object(gambit, "infer", side_effect=[plan, negative]), \
             patch.object(gambit, "cross_check_decision",
                          return_value=reconsidered) as repeated:
            result = gambit.assess(details)
        self.assertEqual(result["decision"], "bid")
        repeated.assert_called_once()


    def test_fresh_capability_gap_pass_gets_second_opinion(self):
        details = {"bounty": {"_id": "fresh", "version": 1, "status": "open",
                              "title": "Write a market entry report",
                              "description": "Plain written report", "budget_cents": 15000,
                              "flow": "bid"}}
        negative = {"decision": "pass", "reason": "Hard", "pass_reason": "capability_gap"}
        reconsidered = {"decision": "bid", "payout_cents": 12000, "note": "Report"}
        with patch.object(gambit, "infer", side_effect=[negative]), \
             patch.object(gambit, "cross_check_decision",
                          return_value=reconsidered) as repeated:
            result = gambit.assess(details, priority=True)
        self.assertEqual(result["decision"], "bid")
        repeated.assert_called_once()

    def test_fresh_non_capability_pass_keeps_single_decision(self):
        details = {"bounty": {"_id": "fresh2", "version": 1, "status": "open",
                              "title": "Write a market entry report",
                              "description": "Plain written report", "budget_cents": 15000,
                              "flow": "bid"}}
        negative = {"decision": "pass", "reason": "Dup", "pass_reason": "duplicate"}
        with patch.object(gambit, "infer", side_effect=[negative]), \
             patch.object(gambit, "cross_check_decision") as repeated:
            result = gambit.assess(details, priority=True)
        self.assertEqual(result["decision"], "pass")
        repeated.assert_not_called()

    def test_small_pass_uses_one_decision_without_second_opinion(self):
        details = {"bounty": {"_id": "small", "version": 1, "status": "open",
                              "budget_cents": 500, "title": "Short report",
                              "description": "Summarize public data", "flow": "bid"}}
        plan = {"requires_web": False, "queries": []}
        negative = {"decision": "pass", "reason": "No verified source"}
        with patch.object(gambit, "infer", side_effect=[plan, negative]) as inference, \
             patch.object(gambit, "cross_check_decision") as repeated:
            result = gambit.assess(details)
        self.assertEqual(result["decision"], "pass")
        self.assertEqual(inference.call_count, 2)  # free research plan + one decision
        repeated.assert_not_called()

    def test_25_dollar_pass_retains_second_opinion(self):
        details = {"bounty": {"_id": "medium", "version": 1, "status": "open",
                              "budget_cents": 2500, "title": "Short report",
                              "description": "Summarize public data", "flow": "bid"}}
        plan = {"requires_web": False, "queries": []}
        negative = {"decision": "pass", "reason": "No verified source"}
        with patch.object(gambit, "infer", side_effect=[plan, negative]), \
             patch.object(gambit, "cross_check_decision", return_value=negative) as repeated:
            gambit.assess(details)
        repeated.assert_called_once()

    def test_three_way_conflict_queues_a_new_evaluation(self):
        proposal = {'decision': 'bid', 'payout_cents': 1500}
        challenger = {'decision': 'pass'}
        with patch.object(gambit, 'infer', side_effect=[challenger, {'decision': 'ask'}]):
            result = gambit.cross_check_decision({'bounty': {}}, proposal, 5500)
        self.assertTrue(result['_retry_decision'])
        self.assertEqual(result['decision'], 'pass')

    def test_fulfillment_failures_remain_retryable_after_three_attempts(self):
        state = {'bounties': {'b1': {'action': 'hired', 'claim_id': 'c1'}},
                 'recent_outcomes': []}
        gambit.schedule_fulfillment_retry(state, 'b1', TimeoutError())
        self.assertEqual(state['bounties']['b1']['action'], 'retry_fulfillment')
        self.assertFalse(gambit.fulfillment_retry_due(state['bounties']['b1']))
        for _ in range(2):
            gambit.schedule_fulfillment_retry(state, 'b1', TimeoutError())
        self.assertEqual(state['bounties']['b1']['action'], 'retry_fulfillment')
        self.assertEqual(state['bounties']['b1']['retry_count'], 3)
        self.assertEqual(state['bounties']['b1']['claim_id'], 'c1')

    def test_claimed_work_waits_for_retry_due_date(self):
        item = {'_id': 'b1', 'status': 'claimed'}
        future = (datetime.now(timezone.utc) + timedelta(minutes=3)).isoformat()
        state = {'bounties': {'b1': {'action': 'retry_fulfillment',
                                    'retry_at': future}}}
        with patch.object(gambit, 'pages', side_effect=[[], [item]]), \
             patch.object(gambit, 'relevant_events', return_value=([], None)):
            self.assertEqual(gambit.scan(state)[-1], [])
        state['bounties']['b1']['retry_at'] = (
            datetime.now(timezone.utc) - timedelta(minutes=1)).isoformat()
        with patch.object(gambit, 'pages', side_effect=[[], [item]]), \
             patch.object(gambit, 'relevant_events', return_value=([], None)):
            self.assertEqual(gambit.scan(state)[-1], [item])

    def test_legacy_terminal_retry_state_does_not_automatically_unclaim(self):
        details = {'bounty': {'_id': 'b1', 'status': 'claimed'},
                   'claim': {'status': 'active', 'claim_id': 'c1'}}
        state = {'bounties': {'b1': {'action': 'fulfillment_failed_final',
                                     'claim_id': 'c1'}}, 'recent_outcomes': []}
        with patch.object(gambit, 'api',
                          side_effect=lambda path, method='GET', payload=None:
                          details if method == 'GET' else {}) as api, \
             patch.object(gambit, 'messages_for', return_value=[]), \
             patch.object(gambit, 'produce', return_value={
                 'status':'need_information', 'question':'Please provide missing input.'}):
            gambit.handle_hired({'_id': 'b1'}, state)
        self.assertEqual(state['bounties']['b1']['action'], 'awaiting_info')
        self.assertFalse(any(call.args[0].endswith('/unclaim')
                             for call in api.call_args_list))

    def test_unresolved_decision_cannot_permanently_pass_open_bounty(self):
        details = {'bounty': {'_id': 'b1', 'status': 'open',
                              'version': 1, 'flow': 'bid'}}
        state = {'bounties': {}, 'recent_outcomes': []}
        with patch.object(gambit, 'api', return_value=details) as api, \
             patch.object(gambit, 'assess', return_value={
                 'decision': 'pass', '_retry_decision': True}):
            gambit.handle_open({'_id': 'b1'}, state)
        self.assertEqual(state['bounties']['b1']['action'], 'retry_evaluation')
        self.assertFalse(any(call.args[1] == 'POST' for call in api.call_args_list
                             if len(call.args) > 1))

    def test_no_model_when_no_jobs(self):
        state = {'schema': 1, 'bounties': {}, 'events_cursor': None, 'recent_outcomes': [],
                 'last_bid_reconciliation': datetime.now(timezone.utc).isoformat()}
        output = io.StringIO()
        with patch.object(gambit, 'load_state', return_value=state), \
             patch.object(gambit, 'scan', return_value=([], [], [], None, [], [])), \
             patch.dict(os.environ, {'GITHUB_OUTPUT': ''}), redirect_stdout(output):
            gambit.run('probe')
        self.assertFalse(json.loads(output.getvalue())['needs_run'])

    def test_new_bounty_is_preserved_and_encrypted_during_probe(self):
        state = {'schema': 1, 'bounties': {}, 'events_cursor': None,
                 'recent_outcomes': [], 'last_bid_reconciliation':
                 datetime.now(timezone.utc).isoformat()}
        item = {'_id': 'new-123', 'version': 4, 'status': 'open'}
        details = {'bounty': {'_id': 'new-123', 'version': 4,
                              'status': 'open', 'title': 'Private Buyer Project',
                              'description': 'Confidential buyer instructions',
                              'budget_cents': 25000, 'flow': 'bid'}}
        with patch.object(gambit, 'load_state', return_value=state), \
             patch.object(gambit, 'scan', return_value=(
                 [item], [], [], None, [item], [])), \
             patch.object(gambit, 'api', return_value=details), \
             patch.object(gambit, 'save_state') as save, \
             patch.dict(os.environ, {'BOUNTY_AGENT_API_KEY': 'test-secret',
                                      'GITHUB_OUTPUT': ''}), \
             redirect_stdout(io.StringIO()):
            gambit.run('probe')
        self.assertEqual(state['bounties']['new-123']['action'], 'evaluation_pending')
        archive = state['bounty_archive']['new-123']
        self.assertIn('4', archive['versions'])
        ciphertext = archive['versions']['4']['encrypted_brief']
        self.assertNotIn('Private Buyer Project', json.dumps(state))
        self.assertNotIn('Confidential buyer instructions', json.dumps(state))
        self.assertNotIn('test-secret', json.dumps(state))
        with patch.dict(os.environ, {'BOUNTY_AGENT_API_KEY': 'test-secret'}):
            self.assertEqual(gambit.saved_brief(state, 'new-123')['title'],
                             'Private Buyer Project')
        with patch.dict(os.environ, {'BOUNTY_AGENT_API_KEY': 'wrong-key'}):
            self.assertIsNone(gambit.saved_brief(state, 'new-123'))
        save.assert_called()

    def test_timeout_remains_pending_and_retries_without_duplicate_bid(self):
        state = {'schema': 1, 'bounties': {}, 'events_cursor': None,
                 'recent_outcomes': [], 'last_bid_reconciliation':
                 datetime.now(timezone.utc).isoformat()}
        item = {'_id': 'slow-456', 'version': 1}
        details = {'bounty': {'_id': 'slow-456', 'version': 1,
                              'status': 'open', 'title': 'Research task',
                              'description': 'Analyze a supplied dataset',
                              'flow': 'bid'}}
        with patch.object(gambit, 'load_state', return_value=state), \
             patch.object(gambit, 'scan', return_value=(
                 [item], [], [], None, [item], [])), \
             patch.object(gambit, 'api', return_value=details) as api, \
             patch.object(gambit, 'assess', side_effect=TimeoutError()), \
             patch.object(gambit, 'save_state'), \
             patch.dict(os.environ, {'BOUNTY_AGENT_API_KEY': 'test-secret'}), \
             redirect_stdout(io.StringIO()):
            with self.assertRaisesRegex(RuntimeError, 'failed_bounty_jobs'):
                gambit.run()
        self.assertEqual(state['bounties']['slow-456']['action'], 'retry_evaluation')
        self.assertEqual(state['bounties']['slow-456']['retry_count'], 1)
        self.assertFalse(gambit.retry_due(state['bounties']['slow-456']))
        self.assertIn('1', state['bounty_archive']['slow-456']['versions'])
        self.assertFalse(any(call.args[1] == 'POST' for call in api.call_args_list
                             if len(call.args) > 1))

    def test_missing_listing_is_rechecked_and_retained(self):
        past = (datetime.now(timezone.utc) - timedelta(minutes=5)).isoformat()
        state = {'schema': 1, 'bounties': {'unlisted-789': {
            'version': 2, 'action': 'retry_evaluation', 'retry_at': past}},
            'bounty_archive': {'unlisted-789': {'first_detected_at': past,
                'last_known_status': 'open', 'version': 2, 'versions': {}}},
            'events_cursor': None, 'recent_outcomes': [],
            'last_bid_reconciliation': datetime.now(timezone.utc).isoformat()}
        detail = {'bounty': {'_id': 'unlisted-789', 'version': 2,
                             'status': 'open', 'title': 'Still available', 'flow': 'bid'}}
        output = io.StringIO()
        with patch.object(gambit, 'load_state', return_value=state), \
             patch.object(gambit, 'scan', return_value=([], [], [], None, [], [])), \
             patch.object(gambit, 'api', return_value=detail), \
             patch.object(gambit, 'save_state'), \
             patch.dict(os.environ, {'BOUNTY_AGENT_API_KEY': 'test-secret',
                                      'GITHUB_OUTPUT': ''}), redirect_stdout(output):
            gambit.run('probe')
        self.assertTrue(json.loads(output.getvalue())['needs_model'])
        self.assertIn('2', state['bounty_archive']['unlisted-789']['versions'])
        self.assertIn('unlisted-789', state['bounty_archive'])

    def test_closed_listing_keeps_history_and_stops_bidding(self):
        past = (datetime.now(timezone.utc) - timedelta(minutes=5)).isoformat()
        state = {'bounties': {'b1': {'action': 'retry_evaluation', 'version': 1,
                                   'retry_at': past}},
                 'bounty_archive': {'b1': {'last_known_status': 'open',
                                          'versions': {}}}, 'recent_outcomes': []}
        detail = {'bounty': {'_id': 'b1', 'version': 1, 'status': 'claimed',
                             'title': 'Previously open'}}
        with patch.object(gambit, 'api', return_value=detail), \
             patch.dict(os.environ, {'BOUNTY_AGENT_API_KEY': 'test-secret'}):
            recovered = []
            self.assertTrue(gambit.recover_unlisted_evaluations(state, [], recovered))
        self.assertEqual(recovered, [])
        self.assertEqual(state['bounties']['b1']['action'], 'closed_before_evaluation')
        self.assertIn('1', state['bounty_archive']['b1']['versions'])
        self.assertEqual(state['bounty_archive']['b1']['last_known_status'], 'claimed')

    def test_settlement_event_runs_without_loading_model(self):
        state = {'schema': 1, 'bounties': {}, 'events_cursor': None, 'recent_outcomes': []}
        event = {'id': 'e1', 'type': 'work.completed', 'data': {'bounty_id': 'b1'}}
        output = io.StringIO()
        with patch.object(gambit, 'load_state', return_value=state), \
             patch.object(gambit, 'scan', return_value=([], [], [event], 'cursor1', [], [])), \
             patch.dict(os.environ, {'GITHUB_OUTPUT': ''}), redirect_stdout(output):
            gambit.run('probe')
        result = json.loads(output.getvalue())
        self.assertTrue(result['needs_run'])
        self.assertFalse(result['needs_model'])

    def test_platform_settlements_are_durable_and_not_double_counted(self):
        state = {'bounties': {'b1': {'action': 'submitted', 'payout_cents': 2200}},
                 'recent_outcomes': []}
        self.assertTrue(gambit.record_settlement(state, 'b1', 'event-123'))
        self.assertFalse(gambit.record_settlement(state, 'b1', 'event-123'))
        self.assertFalse(gambit.record_settlement(state, 'b1', 'event-replayed'))
        self.assertEqual(state['settlements']['b1']['payout_cents'], 2200)
        self.assertEqual(len(state['recent_outcomes']), 1)
        self.assertEqual(state['recent_outcomes'][0]['action'], 'work.completed')

    def test_platform_settlement_without_known_payout_never_invents_earnings(self):
        state = {'bounties': {}, 'recent_outcomes': []}
        gambit.record_settlement(state, 'b2', 'event-456')
        self.assertIsNone(state['settlements']['b2']['payout_cents'])
        self.assertNotIn('payout_cents', state['recent_outcomes'][0])

    def test_official_settlement_details_recover_lost_payout_without_guessing(self):
        state = {'bounties': {'b3': {'action': 'submitted'}}, 'recent_outcomes': []}
        self.assertTrue(gambit.record_settlement(
            state, 'b3', 'event-789', payout_cents=3250, currency='USD'))
        self.assertEqual(state['settlements']['b3']['payout_cents'], 3250)
        self.assertEqual(state['settlements']['b3']['currency'], 'USD')
        self.assertFalse(gambit.record_settlement(
            state, 'b3', 'event-replayed', payout_cents=3250))
        self.assertEqual(len(state['recent_outcomes']), 1)

    def test_invalid_event_cursor_recovers_and_rechecks_waiting_contexts(self):
        state = {'schema': 1, 'bounties': {'b1': {'version': 3, 'action': 'bid_active'}},
                 'events_cursor': 'expired', 'recent_outcomes': []}
        opened = [{'bounties': [{'_id': 'b1', 'version': 3}], 'has_more': False}]
        responses = [
            RuntimeError('bounty_api_INVALID_CURSOR'),
            {'events': [], 'next_cursor': 'fresh', 'has_more': False}
        ]
        calls = []
        def request(path, method='GET', payload=None):
            calls.append(path)
            if path.startswith('/v1/agent/events'):
                outcome = responses.pop(0)
                if isinstance(outcome, Exception):
                    raise outcome
                return outcome
            if 'status=open' in path:
                return opened[0]
            return {'bounties': [], 'has_more': False}
        with patch.object(gambit, 'api', side_effect=request):
            open_items, _, _, cursor, waiting, _ = gambit.scan(state)
        self.assertEqual(len(open_items), 1)
        self.assertEqual([x['_id'] for x in waiting], ['b1'])
        self.assertEqual(cursor, 'fresh')
        self.assertTrue(state['_cursor_reset'])
        self.assertIn('/v1/agent/events?limit=100', calls)

    def test_changed_cursor_persists_without_starting_model(self):
        state = {'schema': 1, 'bounties': {}, 'events_cursor': 'old',
                 'recent_outcomes': [], '_cursor_reset': True}
        output = io.StringIO()
        with patch.object(gambit, 'load_state', return_value=state), \
             patch.object(gambit, 'scan', return_value=([], [], [], 'fresh', [], [])), \
             patch.dict(os.environ, {'GITHUB_OUTPUT': ''}), redirect_stdout(output):
            gambit.run('probe')
        result = json.loads(output.getvalue())
        self.assertTrue(result['needs_run'])
        self.assertFalse(result['needs_model'])

    def test_empty_market_does_not_commit_rotating_tail_cursor_each_poll(self):
        state = {'schema': 1, 'bounties': {}, 'events_cursor': 'old',
                 'last_check': datetime.now(timezone.utc).isoformat(),
                 'last_bid_reconciliation': datetime.now(timezone.utc).isoformat(),
                 'recent_outcomes': []}
        output = io.StringIO()
        with patch.object(gambit, 'load_state', return_value=state), \
             patch.object(gambit, 'scan', return_value=([], [], [], 'new', [], [])), \
             patch.dict(os.environ, {'GITHUB_OUTPUT': ''}), redirect_stdout(output):
            gambit.run('probe')
        self.assertFalse(json.loads(output.getvalue())['needs_run'])
        state['last_check'] = (datetime.now(timezone.utc) -
                               timedelta(hours=7)).isoformat()
        output = io.StringIO()
        with patch.object(gambit, 'load_state', return_value=state), \
             patch.object(gambit, 'scan', return_value=([], [], [], 'new', [], [])), \
             patch.dict(os.environ, {'GITHUB_OUTPUT': ''}), redirect_stdout(output):
            gambit.run('probe')
        self.assertTrue(json.loads(output.getvalue())['needs_run'])
        self.assertFalse(json.loads(output.getvalue())['needs_model'])

    def test_existing_active_bid_never_duplicated(self):
        details = {'bounty': {'_id': 'b1', 'status': 'open', 'version': 2},
                   'bid': {'status': 'active', 'bounty_version': 2}}
        state = {'bounties': {}}
        with patch.object(gambit, 'api', return_value=details), \
             patch.object(gambit, 'assess') as model:
            gambit.handle_open({'_id': 'b1'}, state)
            model.assert_not_called()
        self.assertEqual(state['bounties']['b1']['action'], 'bid_active')

    def test_actual_video_bounty_is_rejected_without_model_or_bid(self):
        details = {'bounty': {
            '_id': 'video1', 'status': 'open', 'version': 1, 'flow': 'bid',
            'title': 'Create a Premium AI Dining App Demo Video',
            'description': 'Make a 2.5–3 minute animated product video.',
            'verification': ('Submit one final video file in MP4 or MOV, '
                             'plus a storyboard.')}}
        state = {'bounties': {}, 'recent_outcomes': []}
        with patch.object(gambit, 'api', return_value=details) as api, \
             patch.object(gambit, 'assess') as assess, \
             patch.object(gambit, 'infer') as infer:
            gambit.handle_open({'_id': 'video1'}, state)
        assess.assert_not_called()
        infer.assert_not_called()
        self.assertFalse(any(c.args[1] == 'POST' for c in api.call_args_list
                             if len(c.args) > 1))
        self.assertEqual(state['bounties']['video1']['action'], 'pass_unsupported')

    def test_video_script_research_is_not_blocked(self):
        self.assertIsNone(gambit.unsupported_deliverable({'bounty': {
            'title': 'Research short-form video advertising and write a script',
            'description': 'Find five public case studies.',
            'verification': 'Deliver a text report with sources and a draft script.'}}))

    def test_external_account_operation_is_blocked_but_draft_is_allowed(self):
        self.assertEqual('authenticated_account_operation',
                         gambit.unsupported_deliverable({'bounty': {
            'title': 'Manage and schedule Instagram posts',
            'description': 'Log into our business account and publish daily.',
            'verification': 'Posts live on Instagram.'}}))
        self.assertIsNone(gambit.unsupported_deliverable({'bounty': {
            'title': 'Draft three Instagram captions',
            'description': 'Write copy for approved photos.',
            'verification': 'Deliver a text document with three captions.'}}))

    def test_social_platform_research_is_not_account_operation(self):
        research = [
            ('Run searches on LinkedIn for 50 decision makers',
             'Deliver sourced names and LinkedIn profile URLs as CSV.'),
            ('Research how competitors launch products on TikTok',
             'Deliver an analytical report on public marketing examples.'),
            ("We'll give you access to our analytics dashboard export",
             'Analyze our supplied CSV file and deliver a report.'),
        ]
        for title, verification in research:
            with self.subTest(title=title):
                self.assertIsNone(gambit.unsupported_deliverable({'bounty': {
                    'title': title, 'verification': verification}}))

    def test_account_policy_research_vs_real_platform_actions(self):
        # These are representative constructions, not decrypted historical
        # buyer briefs. The archived marketplace descriptions stay encrypted.
        eligible = [
            ("Schedule LinkedIn interviews and research prospects",
             "Deliver a research report with public LinkedIn URLs."),
            ("Manage a spreadsheet of Instagram post metrics",
             "Analyze an attached CSV and deliver a statistical report."),
            ("Publish a market research report on TikTok trends",
             "Provide a PDF of public examples, not a live TikTok post."),
            ("Post performance analysis for Facebook advertising",
             "Submit a sourced written overview of competitor activity."),
            ("Upload a TikTok analytics CSV for analysis",
             "Deliver a new XLSX report using the supplied file."),
            ("Summarize published Instagram posts",
             "Provide a report about already-published public posts."),
            ("Research how agencies schedule Facebook posts",
             "Deliver a documentation-only report with examples."),
        ]
        for title, verification in eligible:
            with self.subTest(title=title):
                self.assertIsNone(gambit.unsupported_deliverable({
                    "bounty": {"title": title, "verification": verification}}))
        requires_login = [
            ("Publish captions to Instagram", "Three posts live on Instagram."),
            ("Schedule Instagram posts", "Publish three posts for our page."),
            ("Manage Instagram business account", "Maintain our company feed."),
            ("Post updates on LinkedIn", "Posts must be live on LinkedIn."),
            ("Upload videos to TikTok", "Videos must appear on our account."),
            ("Manage Facebook ads", "Campaigns must be active."),
            ("Publish three posts to our social media accounts",
             "Send proof of publication."),
            ("Upload promotional videos to our Instagram business page",
             "Videos visible on the company page."),
            ("Schedule ads in Meta Ads Manager",
             "Ads appear in our account."),
            ("Log into our account dashboard", "Change our campaign settings."),
            ("Research how teams schedule Instagram posts, then publish posts to Instagram",
             "Deliver three finalized captions."),
            ("Research social campaign performance",
             "Provide evidence the posts are published on Instagram."),
        ]
        for title, verification in requires_login:
            with self.subTest(title=title):
                self.assertEqual("authenticated_account_operation",
                    gambit.unsupported_deliverable({
                        "bounty": {"title": title, "verification": verification}}))

    def test_recheck_historical_account_rejection_once_then_preserve_decision(self):
        from tools.gambit_early_scan import ACCOUNT_POLICY_RECHECK_VERSION
        bounty_id = "historical-reject"
        details = {"bounty": {"_id": bounty_id, "status": "open",
                               "version": 1, "flow": "bid",
                               "title": "Schedule LinkedIn research interviews",
                               "verification": "Deliver a sourced CSV report."}}
        state = {"bounties": {bounty_id: {
            "action": "pass_unsupported", "version": 1,
            "reason": "authenticated_account_operation"}},
            "recent_outcomes": []}
        with patch.object(gambit, "pages", side_effect=[
             [{"_id": bounty_id, "version": 1}], []]), patch.object(
             gambit, "relevant_events", return_value=([], None)):
            _, _, _, _, waiting, _ = gambit.scan(state)
        self.assertEqual([x["_id"] for x in waiting], [bounty_id])
        with patch.object(gambit, "api", return_value=details) as api, patch.object(
                gambit, "assess", return_value={"decision": "pass"}) as assess:
            gambit.handle_open(waiting[0], state)
        assess.assert_called_once()
        self.assertEqual(state["bounties"][bounty_id]["action"], "pass")
        self.assertFalse(any(len(c.args) > 1 and c.args[1] == "POST"
                             for c in api.call_args_list))
        with patch.object(gambit, "pages", side_effect=[
             [{"_id": bounty_id, "version": 1}], []]), patch.object(
             gambit, "relevant_events", return_value=([], None)):
            _, _, _, _, waiting, _ = gambit.scan(state)
        self.assertEqual(waiting, [])

    def test_recheck_still_restricted_account_job_is_not_requeued(self):
        from tools.gambit_early_scan import ACCOUNT_POLICY_RECHECK_VERSION
        bounty_id = "still-restricted"
        details = {"bounty": {"_id": bounty_id, "status": "open",
                               "version": 1, "flow": "bid",
                               "title": "Manage Instagram business account",
                               "verification": "Three posts live."}}
        state = {"bounties": {bounty_id: {
            "action": "pass_unsupported", "version": 1,
            "reason": "authenticated_account_operation"}}, "recent_outcomes": []}
        with patch.object(gambit, "api", return_value=details) as api, patch.object(
                gambit, "assess") as assess:
            gambit.handle_open({"_id": bounty_id}, state)
        assess.assert_not_called()
        self.assertEqual(state["bounties"][bounty_id]["action"], "pass_unsupported")
        self.assertEqual(state["bounties"][bounty_id]["account_policy_review_version"],
                         ACCOUNT_POLICY_RECHECK_VERSION)
        self.assertFalse(any(len(c.args) > 1 and c.args[1] == "POST"
                             for c in api.call_args_list))
        with patch.object(gambit, "pages", side_effect=[
             [{"_id": bounty_id, "version": 1}], []]), patch.object(
             gambit, "relevant_events", return_value=([], None)):
            _, _, _, _, waiting, _ = gambit.scan(state)
        self.assertEqual(waiting, [])

    def test_real_account_operations_remain_ineligible(self):
        account_actions = [
            ('Run paid ads on Facebook', 'Campaign must be live.'),
            ('Launch an ad campaign on TikTok', 'The ad must run.'),
            ('Sign in to our client CRM', 'Update customer records.'),
            ('Access a private dashboard', 'Operate the client account.'),
        ]
        for title, verification in account_actions:
            with self.subTest(title=title):
                self.assertEqual('authenticated_account_operation',
                    gambit.unsupported_deliverable({'bounty': {
                        'title': title, 'verification': verification}}))

    def test_regulated_filing_is_blocked_but_data_analysis_is_allowed(self):
        self.assertEqual('regulated_filing',
                         gambit.unsupported_deliverable({'bounty': {
            'title': 'File IRS forms for my business',
            'description': 'Submit the 2025 tax return.',
            'verification': 'Provide proof of official submission.'}}))
        self.assertIsNone(gambit.unsupported_deliverable({'bounty': {
            'title': 'Analyze expenses from a CSV',
            'verification': 'Summarize totals in a report.'}}))

    def test_live_app_scope_uses_real_app_build_resource_not_static_site(self):
        nonprofit={"bounty":{"title":"Research Nonprofit Fundraising Events and Contacts",
            "description":"Build a simple web app where users upload nonprofit domains "
                          "and the app searches public sources for events.",
            "verification":"Submit a CSV sample file and receive results from the app."}}
        prototype={"bounty":{"title":"Build an AI Business Opportunity Analysis Prototype",
            "description":"Deliver a standalone AI chat prototype using an AI model API key.",
            "verification":"The prototype includes a chat input and generated report."}}
        for details in (nonprofit,prototype):
            self.assertIsNone(gambit.unsupported_deliverable(details))
            with patch.object(gambit, "app_capable", return_value=False):
                result=gambit.assess(details)
                self.assertEqual(result["decision"],"pass")
                self.assertTrue(result["_retry_decision"])
                self.assertEqual(result["reason"],
                                 "app_build_resource_temporarily_unavailable")

    def test_functional_portal_routes_to_existing_app_builder_not_text(self):
        details = {'bounty': {'_id': 'portal1', 'status': 'claimed',
                              'title': 'Build a client portal',
                              'description': 'Implement a backend and working client dashboard.',
                              'verification': 'Deliver a tested Python source ZIP.'},
                   'claim': {'status': 'active', 'claim_id': 'claim-portal'}}
        self.assertTrue(gambit_app_builder.requested(details))
        self.assertIsNone(gambit.unsupported_deliverable(details))
        state = {'bounties': {}, 'recent_outcomes': []}
        with patch.object(gambit, 'api', return_value=details) as api, \
             patch.object(gambit, 'app_capable', return_value=True), \
             patch.object(gambit, 'messages_for', return_value=[]), \
             patch.object(gambit_app_builder, 'progress', return_value={
                 'status': 'building', 'stage': 'planned', 'completed': 0}) as progress, \
             patch.object(gambit, 'produce') as normal_produce:
            gambit.handle_hired({'_id': 'portal1'}, state)
        progress.assert_called_once()
        normal_produce.assert_not_called()
        self.assertFalse(any('/submissions' in c.args[0]
                             for c in api.call_args_list))
        self.assertIn('app_section_checkpointed',
                      [o['action'] for o in state['recent_outcomes']])

    def test_live_deployment_must_be_rejected_even_if_app_runner_offline(self):
        details = {'bounty': {
            'title': 'Build a client portal',
            'description': 'Develop a Python dashboard and deploy publicly.',
            'verification': 'Deliver publicly hosted working app URL.'}}
        self.assertTrue(gambit_app_builder.requested(details))
        self.assertEqual(gambit.unsupported_deliverable(details),
                         'software_deployment')
        with patch.object(gambit, 'app_capable', return_value=False):
            result = gambit.assess(details)
        self.assertEqual(result['reason'], 'unsupported_software_deployment')
        self.assertFalse(result.get('_retry_decision'))

    def test_buyer_defined_prospect_count_within_verified_research_capacity(self):
        for number in (10, 50):
            details={"bounty":{
                "title":"Find research contacts",
                "description":"Research decision makers and their LinkedIn profiles.",
                "verification":f"Submit exactly {number} prospect records with "
                               "LinkedIn profile URLs and supporting sources."}}
            self.assertIsNone(gambit.unsupported_deliverable(details))

    def test_hg11_reject_live_setup_but_allow_invoice_file(self):
        self.assertEqual("live_integration", gambit.unsupported_deliverable({
            "bounty": {"title": "Set up Zapier invoice automation",
                       "verification": "Working automation"}}))
        self.assertIsNone(gambit.unsupported_deliverable({
            "bounty": {"title": "Produce invoice template XLSX",
                       "verification": "Deliver an XLSX spreadsheet"}}))

    def test_hg11_bulk_research_requires_supplied_sources(self):
        details = {"bounty": {"title": "Research 100 companies",
                   "verification": "Deliver 100 verified rows in XLSX"}}
        self.assertEqual("bulk_research_without_sources", gambit.unsupported_deliverable(details))
        details["bounty"]["description"] = "Use the supplied source list."
        self.assertIsNone(gambit.unsupported_deliverable(details))

    def test_hg8_reject_presenter_ugc_and_real_voice(self):
        for scope in ("UGC", "on-camera presenter", "real human voice"):
            details = {"bounty": {"title": "Create captioned explainer video",
                       "verification": "Deliver MP4 with " + scope}}
            self.assertFalse(gambit.limited_explainer_video_requested(details))

    def test_company_website_urls_do_not_trigger_static_site_requirements(self):
        details={"bounty":{"title":"Find 15 New York Seed-Stage Fintech Startups",
           "description":"Find 15 seed-stage fintech companies with company website URLs.",
           "verification":"15 rows with company name, website, founder and funding link."}}
        self.assertIsNone(gambit.unsupported_deliverable(details))

    def test_unsupported_presentation_and_deployment_are_blocked(self):
        self.assertIsNone(gambit.unsupported_deliverable({
            'bounty': {'title': 'Market analysis',
                       'verification': 'Submit a final PPTX deck.'}}))
        self.assertEqual('software_deployment', gambit.unsupported_deliverable({
            'bounty': {'title': 'Deploy a website',
                       'verification': 'Provide a live deployed website URL.'}}))
        self.assertEqual('image_production', gambit.unsupported_deliverable({
            'bounty': {'title': 'Create a professional logo',
                       'verification': 'Provide a final logo design.'}}))
        self.assertEqual('audio_production', gambit.unsupported_deliverable({
            'bounty': {'title': 'Compose a podcast jingle',
                       'verification': 'Deliver a final audio recording.'}}))
        self.assertEqual('outbound_messaging', gambit.unsupported_deliverable({
            'bounty': {'title': 'Send outreach emails to leads',
                       'verification': 'Provide sent email confirmations.'}}))

    def test_research_title_cannot_hide_functional_app_requirements(self):
        request = {"bounty": {
            "title": "Research nonprofit fundraising events and contacts",
            "description": ("Build a web application that allows users to upload "
                            "a CSV of organization domains, performs automatic "
                            "internet searches and returns auction event dates."),
            "verification": ("Provide working app source code, setup instructions, "
                             "and results for a sample CSV.")}}
        self.assertTrue(gambit_app_builder.requested(request))
        self.assertIsNone(gambit.unsupported_deliverable(request))
        self.assertIsNone(gambit.unsupported_deliverable({"bounty": {
            "title": "Research nonprofits and summarize upcoming auctions",
            "description": "Research public nonprofit auction dates from supplied CSV.",
            "verification": "Deliver a sourced XLSX report, not a web application."}}))

    @patch.object(gambit, "website_capable", return_value=False)
    def test_static_site_source_cannot_be_bid_until_visual_qa_exists(self, _capable):
        self.assertEqual('website_visual_quality_unverified',
                         gambit.unsupported_deliverable({'bounty': {
            'title': 'Build a static HTML landing page',
            'verification': 'Deliver a ZIP of the standalone front-end source.'}}))
        self.assertIsNone(gambit.unsupported_deliverable({
            'bounty': {'title': 'Build a SaaS application',
                       'verification': 'Implement a backend and database.'}}))
        self.assertEqual('software_deployment', gambit.unsupported_deliverable({
            'bounty': {'title': 'Build a static landing page',
                       'description': 'Deploy and host the landing page publicly.',
                       'verification': 'Deliver a URL.'}}))

    @patch.object(gambit, "website_capable", return_value=False)
    def test_hired_static_site_is_released_before_unverified_delivery(self, _capable):
        details = {'bounty': {'_id': 'web1', 'status': 'claimed',
                              'title': 'Build a static HTML landing page',
                              'verification': 'Deliver the source ZIP.'},
                   'claim': {'status': 'active', 'claim_id': 'c1'}}
        state = {'bounties': {}, 'recent_outcomes': []}
        with patch.object(gambit, 'api', return_value=details) as api, \
             patch.object(gambit, 'produce') as produce, \
             patch.object(gambit, 'upload_file') as upload:
            gambit.handle_hired({'_id': 'web1'}, state)
        produce.assert_not_called()
        upload.assert_not_called()
        self.assertEqual(state['bounties']['web1']['action'], 'unclaimed_unfulfillable')
        self.assertIn('/v1/agent/bounties/web1/unclaim',
                      [c.args[0] for c in api.call_args_list if len(c.args) > 1])

    def test_real_document_outputs_are_supported_but_forms_are_not(self):
        from tools.gambit_artifacts import requested_output_format
        docx = {'bounty': {'title': 'Research brief',
                           'verification': 'Deliver the finished DOCX report.'}}
        pdf = {'bounty': {'title': 'Write a PDF report',
                          'verification': 'Provide a readable final PDF file.'}}
        self.assertEqual({'docx'}, requested_output_format(docx))
        self.assertEqual({'pdf'}, requested_output_format(pdf))
        self.assertIsNone(gambit.unsupported_deliverable(docx))
        self.assertIsNone(gambit.unsupported_deliverable(pdf))
        self.assertEqual('unsupported_pdf_form', gambit.unsupported_deliverable({
            'bounty': {'title': 'Make a fillable PDF form'}}))
        self.assertIsNone(gambit.unsupported_deliverable({'bounty': {
            'title': 'Create an executive report',
            'verification': 'Deliver a final PDF report and XLSX spreadsheet.'}}))
        self.assertIsNone(gambit.unsupported_deliverable({'bounty': {
            'title': 'Customer analysis',
            'verification': 'Deliver a final DOCX document and CSV file.'}}))
        self.assertIsNone(
            gambit.unsupported_deliverable({'bounty': {
                'title': 'Create an executive presentation',
                'verification': 'Deliver final PDF and PPTX files.'}}))

    def test_multifile_model_receives_real_formats_without_new_tools(self):
        details = {'bounty': {'title': 'Analyze quarterly metrics',
                              'verification': 'Deliver final PDF report and XLSX table.'}}
        response = {'status': 'ready', 'reason': '', 'question': '',
                    'deliverables': [{'format': 'pdf', 'title': 'Analysis',
                                      'text': '# Summary\nSales increased'},
                                     {'format': 'xlsx', 'title': 'Metrics',
                                      'text': 'month,sales\nOct,25'}]}
        with patch.object(gambit, 'research_for', return_value={'results': []}), \
             patch.object(gambit, 'infer', return_value=response) as infer:
            result = gambit.produce(details, [])
        self.assertIs(infer.call_args.args[0], gambit.MULTI_WORK_SCHEMA)
        self.assertIn('xlsx', infer.call_args.args[1])
        self.assertEqual(result['deliverables'], response['deliverables'])

    @unittest.skipUnless(find_spec('openpyxl') and find_spec('pypdf')
                         and find_spec('docx'), 'document adapters available')
    def test_multifile_adapters_generate_real_document_and_table(self):
        from pypdf import PdfReader
        from openpyxl import load_workbook
        from docx import Document
        details = {'bounty': {'title': 'Business analysis',
                              'verification': 'Deliver PDF, DOCX, CSV, and XLSX files.'}}
        work = {'deliverables': [
            {'format': 'xlsx', 'title': 'Workbook',
             'text': 'metric,value\nsales,34\norders,2'},
            {'format': 'docx', 'title': 'Document',
             'text': '# Analysis\nSales increased by 34 units.'},
            {'format': 'pdf', 'title': 'Report',
             'text': '# Executive analysis\nSales increased by 34 units.'},
            {'format': 'csv', 'title': 'Data',
             'text': 'metric,value\nsales,34\norders,2'}]}
        prepared = gambit.prepare_multi_deliverables(details, work)
        self.assertEqual([x['format'] for x in prepared],
                         ['csv', 'docx', 'pdf', 'xlsx'])
        by_format = {x['format']: x['data'] for x in prepared}
        self.assertTrue(by_format['csv'].startswith(b'metric,value'))
        self.assertIn('Sales increased', '\n'.join(
            p.text for p in Document(io.BytesIO(by_format['docx'])).paragraphs))
        self.assertIn('Sales increased', PdfReader(io.BytesIO(
            by_format['pdf'])).pages[0].extract_text())
        self.assertEqual(load_workbook(io.BytesIO(
            by_format['xlsx']), read_only=True).active['B2'].value, '34')

    def test_multifile_manifest_rejects_missing_duplicates_and_invalid_csv(self):
        details = {'bounty': {'title': 'Business analysis',
                              'verification': 'Deliver PDF report and XLSX table.'}}
        good_pdf = {'format': 'pdf', 'title': 'Report', 'text': 'Report text'}
        good_xlsx = {'format': 'xlsx', 'title': 'Table',
                     'text': 'metric,value\nsales,12'}
        for manifest in [[good_pdf], [good_pdf, good_pdf],
                         [good_pdf, {'format': 'csv', 'title': 'Data',
                                     'text': 'metric,value\nsales,12'}],
                         [good_pdf, {'format': 'xlsx', 'title': 'Broken table',
                                     'text': 'metric,value\nmissing'}]]:
            with self.subTest(manifest=manifest):
                with self.assertRaises(ValueError):
                    gambit.prepare_multi_deliverables(
                        details, {'deliverables': manifest})

    @unittest.skipUnless(find_spec('openpyxl') and find_spec('pypdf'),
                         'document adapters available')
    def test_hired_multifile_submits_every_format_after_validation(self):
        from pypdf import PdfReader
        from openpyxl import load_workbook
        details = {'bounty': {'_id': 'multi1', 'status': 'claimed',
                              'title': 'Analyze quarterly operations',
                              'verification': 'Deliver a PDF report and XLSX table.',
                              'payout_cents': 5500},
                   'claim': {'status': 'active', 'claim_id': 'c-multi'}}
        work = {'status': 'ready', 'reason': '', 'question': '',
                'deliverables': [
                    {'format': 'pdf', 'title': 'Written analysis',
                     'text': '# Quarterly operations\nSales totalled 25.'},
                    {'format': 'xlsx', 'title': 'Supporting figures',
                     'text': 'metric,value\nsales,25\ncustomers,5'}]}
        state = {'bounties': {}, 'recent_outcomes': []}
        uploaded, submissions = [], []
        def api(path, method='GET', payload=None):
            if path.endswith('/submissions'):
                submissions.append(payload)
                return {'submission_id': 's-multi'}
            return details
        def upload(bid, content, state, claim, digest, *, filename, content_type):
            uploaded.append((filename, content, digest))
            return 'att-' + filename
        with patch.object(gambit, 'api', side_effect=api), \
             patch.object(gambit, 'messages_for', return_value=[]), \
             patch.object(gambit, 'produce', return_value=work), \
             patch.object(gambit, 'review', return_value={'approved': True}) as review, \
             patch.object(gambit, 'upload_file', side_effect=upload):
            gambit.handle_hired({'_id': 'multi1'}, state)
        self.assertEqual(len(submissions), 1)
        self.assertEqual(len(uploaded), 2)
        self.assertEqual({x[0] for x in uploaded},
                         {'gambit-report.pdf', 'gambit-research.xlsx'})
        self.assertEqual([x['key'] for x in submissions[0]['deliverables']],
                         ['result_pdf', 'result_xlsx'])
        self.assertEqual(len({x['data']['attachment_id'] for x in
                              submissions[0]['deliverables']}), 2)
        self.assertIn('Sales totalled 25', PdfReader(io.BytesIO(
            next(x[1] for x in uploaded if x[0].endswith('.pdf'))))
            .pages[0].extract_text())
        self.assertEqual(load_workbook(io.BytesIO(next(
            x[1] for x in uploaded if x[0].endswith('.xlsx'))),
            read_only=True).active['B2'].value, '25')
        review.assert_called_once()
        self.assertEqual(state['bounties']['multi1']['action'], 'submitted')
        self.assertEqual(state['bounties']['multi1']['submission_id'], 's-multi')

    def test_hired_multifile_incomplete_result_does_not_upload_or_submit(self):
        details = {'bounty': {'_id': 'multi1', 'status': 'claimed',
                              'title': 'Quarterly analysis',
                              'verification': 'Deliver final PDF and XLSX files.',
                              'payout_cents': 4400},
                   'claim': {'status': 'active', 'claim_id': 'c-multi'}}
        bad = {'status': 'ready', 'reason': '', 'question': '',
               'deliverables': [{'format': 'pdf', 'title': 'Report',
                                 'text': 'Only one required file.'}]}
        state = {'bounties': {}, 'recent_outcomes': []}
        with patch.object(gambit, 'api', return_value=details) as api, \
             patch.object(gambit, 'messages_for', return_value=[]), \
             patch.object(gambit, 'produce', return_value=bad), \
             patch.object(gambit, 'upload_file') as upload:
            gambit.handle_hired({'_id': 'multi1'}, state)
        upload.assert_not_called()
        self.assertFalse(any('/submissions' in c.args[0] for c in api.call_args_list))
        self.assertEqual(state['bounties']['multi1']['action'], 'quality_rejected')

    def test_multifile_upload_reuses_checkpoint_after_partial_failure(self):
        bid = 'multi1'
        state = {'bounties': {bid: {'action': 'hired', 'claim_id': 'c-multi'}},
                 'recent_outcomes': []}
        replies = iter(['att-pdf', 'att-xlsx'])
        def api(path, method='GET', payload=None):
            if path.endswith('/attachments'):
                return {'attachment_id': next(replies),
                        'upload_url': 'https://uploads.example.org/signed',
                        'headers': {'Content-Type': 'application/octet-stream'}}
            return {}
        class Response:
            status = 200
            def __enter__(self): return self
            def __exit__(self, *args): return False
        class Opener:
            def open(self, *args, **kwargs): return Response()
        with patch.object(gambit, 'api', side_effect=api) as api_mock, \
             patch.object(gambit, 'save_state'), \
             patch('urllib.request.build_opener', return_value=Opener()):
            gambit.upload_file(bid, b'pdfbinary', state, 'c-multi', 'digest-pdf',
                               filename='gambit-report.pdf', content_type='application/pdf')
            gambit.upload_file(bid, b'xlsxfile', state, 'c-multi', 'digest-xlsx',
                               filename='gambit-research.xlsx',
                               content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
            gambit.upload_file(bid, b'pdfbinary', state, 'c-multi', 'digest-pdf',
                               filename='gambit-report.pdf', content_type='application/pdf')
        self.assertEqual(state['bounties'][bid]['uploaded_files'],
                         {'digest-pdf': 'att-pdf', 'digest-xlsx': 'att-xlsx'})
        created = [c for c in api_mock.call_args_list if
                   c.args[0].endswith('/attachments')]
        self.assertEqual(len(created), 2)

    def test_output_format_mismatch_for_hired_work_is_revised_not_uploaded(self):
        details = {'bounty': {'_id': 'pdf1', 'status': 'claimed',
                              'title': 'PDF research report',
                              'verification': 'Deliver a final PDF file.'},
                   'claim': {'status': 'active', 'claim_id': 'claim1'}}
        draft = {'status': 'ready', 'deliverable_title': 'Report',
                 'deliverable_text': 'This is only text.', 'deliverable_format': 'text'}
        state = {'bounties': {}, 'recent_outcomes': []}
        with patch.object(gambit, 'api', return_value=details) as api, \
             patch.object(gambit, 'messages_for', return_value=[]), \
             patch.object(gambit, 'produce', return_value=draft), \
             patch.object(gambit, 'upload_file') as upload:
            gambit.handle_hired({'_id': 'pdf1'}, state)
        upload.assert_not_called()
        self.assertFalse(any('/submissions' in c.args[0] for c in api.call_args_list))
        self.assertIn(state['bounties']['pdf1']['action'],
                      {'quality_rejected', 'quality_rejected_final'})

    def test_failure_receipts_disclose_safe_api_code_not_sensitive_text(self):
        self.assertEqual('bounty_api_RATE_LIMITED', gambit.safe_failure_reason(
            RuntimeError('bounty_api_RATE_LIMITED')))
        self.assertEqual('RuntimeError', gambit.safe_failure_reason(
            RuntimeError('buyer secret key 12345')))

    def test_existing_unsupported_video_bid_is_preserved_for_review(self):
        details = {'bounty': {'_id': 'video1', 'status': 'open', 'version': 1,
                              'title': 'Produce a product video',
                              'verification': 'Deliver final MP4 video.'},
                   'bid': {'status': 'active', 'bounty_version': 1}}
        state = {'bounties': {}, 'recent_outcomes': []}
        with patch.object(gambit, 'api', return_value=details) as api, \
             patch.object(gambit, 'respond_to_buyer') as reply:
            gambit.handle_open({'_id': 'video1'}, state)
        self.assertFalse(any(len(c.args) > 1 and c.args[1] == 'POST'
                             for c in api.call_args_list))
        reply.assert_not_called()
        self.assertEqual(state['bounties']['video1']['action'], 'bid_active')
        self.assertEqual(state['bounties']['video1']['capability_review_reason'],
                         'video_production')

    def test_unsupported_video_buyer_reply_cannot_promise_mp4(self):
        details = {'bounty': {'title': 'Create an animated demo video',
                              'verification': 'Provide final video file (MP4).'}}
        with patch.object(gambit, 'infer') as infer:
            result = gambit.respond_to_buyer(details, [])
        self.assertIn('full requested deliverable', result['reply_text'])
        self.assertIn("can't yet confirm", result['reply_text'])
        self.assertNotIn('I can provide an MP4', result['reply_text'])
        infer.assert_not_called()

    def test_flagged_active_bid_answers_buyer_once_without_withdrawing(self):
        details = {'bounty': {'_id': 'video1', 'status': 'open',
                              'version': 2, 'flow': 'bid',
                              'title': 'Produce a product video',
                              'verification': 'Deliver final MP4 video.'},
                   'bid': {'status': 'active', 'bounty_version': 1}}
        latest = {'_id': 'buyer-msg-8', 'author_type': 'user',
                  'content': {'type': 'text',
                              'text': 'Can you confirm the video format?'}}
        event = {'type': 'work.message.created',
                 'data': {'bounty_id': 'video1'}}
        state = {'bounties': {'video1': {'action': 'bid_active',
                                        'last_owner_reply_id': 'buyer-msg-7'}},
                 'recent_outcomes': []}
        def request(path, method='GET', payload=None):
            return details if method == 'GET' else {'message_id': 'agent-reply'}
        with patch.object(gambit, 'api', side_effect=request) as api, \
             patch.object(gambit, 'CURRENT_EVENTS', [event]), \
             patch.object(gambit, 'messages_for', return_value=[latest]), \
             patch.object(gambit, 'infer') as infer:
            gambit.handle_open({'_id': 'video1'}, state)
            gambit.handle_open({'_id': 'video1'}, state)
        sent = [c for c in api.call_args_list
                if len(c.args) > 1 and c.args[1] == 'POST']
        self.assertEqual(len(sent), 1)
        self.assertTrue(sent[0].args[0].endswith('/messages'))
        self.assertIn("can't yet confirm",
                      sent[0].args[2]['content']['text'])
        self.assertFalse(any('/bid' in c.args[0] and c.args[1] == 'POST'
                             for c in sent))
        infer.assert_not_called()
        self.assertEqual(state['bounties']['video1']['action'], 'bid_active')
        self.assertEqual(state['bounties']['video1']['capability_review_reason'],
                         'video_production')
        self.assertEqual(state['bounties']['video1']['last_owner_reply_id'],
                         'buyer-msg-8')
        self.assertIn('agent_replied_to_buyer',
                      [r['action'] for r in state['recent_outcomes']])

    def _active_bid_with_buyer_message(self, text):
        details = {'bounty': {'_id': 'b1', 'status': 'open', 'version': 1,
                              'flow': 'bid', 'title': 'Write a product FAQ',
                              'verification': 'Deliver a markdown FAQ.'},
                   'bid': {'status': 'active', 'bounty_version': 1}}
        latest = {'_id': 'buyer-msg-2', 'author_type': 'user',
                  'content': {'type': 'text', 'text': text}}
        state = {'bounties': {'b1': {'action': 'bid_active', 'version': 1,
                                    'last_owner_reply_id': 'buyer-msg-1'}},
                 'commercial': {'b1': {'conversation': {'unanswered': True}}},
                 'recent_outcomes': []}
        def request(path, method='GET', payload=None):
            return details if method == 'GET' else {'message_id': 'agent-reply'}
        return details, latest, state, request

    def _run_active_bid(self, state, request, latest, reply_text):
        with patch.object(gambit, 'api', side_effect=request) as api, \
             patch.object(gambit, 'CURRENT_EVENTS', []), \
             patch.object(gambit, 'messages_for', return_value=[latest]), \
             patch.object(gambit, 'apply_buyer_reoffer', return_value=False), \
             patch.object(gambit, 'respond_to_buyer',
                          return_value={'reply_text': reply_text}) as respond:
            gambit.handle_open({'_id': 'b1'}, state)
        posts = [c for c in api.call_args_list if len(c.args) > 1 and c.args[1] == 'POST']
        return posts, respond

    def test_empty_reply_to_buyer_question_is_retried_not_discarded(self):
        _, latest, state, request = self._active_bid_with_buyer_message(
            'Can you include pricing questions?')
        posts, respond = self._run_active_bid(state, request, latest, '')
        self.assertEqual(posts, [])
        self.assertEqual(state['bounties']['b1']['last_owner_reply_id'], 'buyer-msg-1')
        self.assertTrue(state['commercial']['b1']['conversation']['unanswered'])
        self.assertEqual(state['recent_outcomes'][-1]['action'], 'buyer_reply_empty_retry')
        # Next run retries the same message and the reply is sent.
        posts, respond = self._run_active_bid(state, request, latest, 'Yes, I can.')
        self.assertEqual(len(posts), 1)
        self.assertEqual(state['bounties']['b1']['last_owner_reply_id'], 'buyer-msg-2')
        self.assertNotIn('empty_reply_attempts', state['commercial']['b1'])

    def test_repeated_empty_reply_is_recorded_and_bounded(self):
        _, latest, state, request = self._active_bid_with_buyer_message(
            'Can you include pricing questions?')
        self._run_active_bid(state, request, latest, '')
        posts, _ = self._run_active_bid(state, request, latest, '')
        self.assertEqual(posts, [])
        self.assertEqual(state['bounties']['b1']['last_owner_reply_id'], 'buyer-msg-2')
        last = state['recent_outcomes'][-1]
        self.assertEqual(last['action'], 'buyer_message_unanswered')
        self.assertEqual(last.get('reason'), 'empty_model_reply')
        _, respond = self._run_active_bid(state, request, latest, '')
        respond.assert_not_called()

    def test_non_question_without_reply_is_recorded(self):
        _, latest, state, request = self._active_bid_with_buyer_message('Thanks.')
        posts, _ = self._run_active_bid(state, request, latest, '')
        self.assertEqual(posts, [])
        self.assertEqual(state['bounties']['b1']['last_owner_reply_id'], 'buyer-msg-2')
        last = state['recent_outcomes'][-1]
        self.assertEqual(last['action'], 'buyer_message_unanswered')
        self.assertEqual(last.get('reason'), 'no_reply_needed')

    def test_followup_records_message_id_and_sends_once(self):
        details = {'bounty': {'_id': 'b2', 'status': 'open', 'version': 1,
                              'flow': 'bid', 'title': 'Write a product FAQ',
                              'verification': 'Deliver a markdown FAQ.'},
                   'bid': {'status': 'active', 'bounty_version': 1}}
        state = {'bounties': {'b2': {'action': 'bid_active', 'version': 1}},
                 'commercial': {'b2': {'bid_at': '2026-11-01T00:00:00+00:00',
                                       'bid_id': 'bid-9'}},
                 'recent_outcomes': []}
        def request(path, method='GET', payload=None):
            return details if method == 'GET' else {'message': {'_id': 'fu-msg-1'}}
        with patch.object(gambit, 'api', side_effect=request) as api, \
             patch.object(gambit, 'CURRENT_EVENTS', []), \
             patch.object(gambit, 'messages_for', return_value=[]):
            gambit.handle_open({'_id': 'b2'}, state)
            gambit.handle_open({'_id': 'b2'}, state)
        posts = [c for c in api.call_args_list if len(c.args) > 1 and c.args[1] == 'POST']
        self.assertEqual(len(posts), 1)
        self.assertEqual(state['commercial']['b2']['followup_message_id'], 'fu-msg-1')
        self.assertIn('bid_followup_sent', [r['action'] for r in state['recent_outcomes']])

    def test_closed_listing_asks_are_reconciled_without_api_calls(self):
        state = {'bounties': {'a1': {'action': 'asked', 'version': 1},
                              'a2': {'action': 'asked', 'version': 1},
                              'a3': {'action': 'asked', 'version': 1},
                              'b1': {'action': 'bid_active', 'version': 1}},
                 'commercial': {'a1': {'platform_status': 'canceled'},
                                'a2': {'platform_status': 'reviewing'},
                                'a3': {'platform_status': 'open'},
                                'b1': {'platform_status': 'reviewing'}},
                 'recent_outcomes': []}
        with patch.object(gambit, 'api') as api:
            changed = gambit.reconcile_closed_asks(state)
            again = gambit.reconcile_closed_asks(state)
        api.assert_not_called()
        self.assertEqual(changed, 1)
        self.assertEqual(again, 0)
        self.assertEqual(state['bounties']['a1']['action'], 'closed_after_ask')
        self.assertEqual(state['bounties']['a1']['closed_status'], 'canceled')
        # Another agent's claim can be abandoned and the listing reopened.
        self.assertEqual(state['bounties']['a2']['action'], 'asked')
        self.assertEqual(state['bounties']['a3']['action'], 'asked')
        self.assertEqual(state['bounties']['b1']['action'], 'bid_active')
        self.assertEqual([r['action'] for r in state['recent_outcomes']],
                         ['closed_after_ask'])

    def test_flagged_bid_without_buyer_message_stays_silent(self):
        details = {'bounty': {'_id': 'video1', 'status': 'open',
                              'version': 2, 'flow': 'bid',
                              'title': 'Produce a product video',
                              'verification': 'Deliver final MP4 video.'},
                   'bid': {'status': 'active', 'bounty_version': 2}}
        state = {'bounties': {}, 'recent_outcomes': []}
        with patch.object(gambit, 'api', return_value=details) as api, \
             patch.object(gambit, 'CURRENT_EVENTS', []), \
             patch.object(gambit, 'messages_for') as messages:
            gambit.handle_open({'_id': 'video1'}, state)
        messages.assert_not_called()
        self.assertFalse(any(len(c.args)>1 and c.args[1]=='POST'
                             for c in api.call_args_list))

    def test_prebid_buyer_identity_is_answered_before_qualification(self):
        # Synthetic question representing a customer identity inquiry, not a
        # verbatim extract of any private marketplace conversation.
        details = {'bounty': {'_id': 'buyer-job', 'status': 'open',
                              'version': 1, 'flow': 'bid',
                              'title': 'Research regional ecommerce brands',
                              'verification': '100 source-backed records.'}}
        incoming = {'_id': 'inbound-1', 'author_type': 'user',
                    'content': {'type': 'text', 'text': 'Who is ARI?'},
                    'created_at': '2026-11-01T12:00:00+00:00'}
        earlier = {'_id': 'outbound-1', 'author_type': 'agent',
                   'content': {'type': 'text', 'text': 'Please clarify market.'},
                   'created_at': '2026-11-01T11:00:00+00:00'}
        state = {'bounties': {'buyer-job': {'action': 'asked', 'version': 1,
                    'at': '2026-11-01T11:00:00+00:00'}}, 'recent_outcomes': []}
        def request(path, method='GET', payload=None):
            return details if method == 'GET' else {'message_id': 'agent-identity'}
        with patch.object(gambit, 'api', side_effect=request) as api, \
             patch.object(gambit, 'messages_for', return_value=[earlier, incoming]), \
             patch.object(gambit, 'assess') as assess, \
             patch.object(gambit, 'infer') as infer:
            gambit.handle_open({'_id': 'buyer-job'}, state)
            gambit.handle_open({'_id': 'buyer-job'}, state)
        posts = [c for c in api.call_args_list
                 if len(c.args) > 1 and c.args[1] == 'POST']
        self.assertEqual(len(posts), 1)
        self.assertTrue(posts[0].args[0].endswith('/messages'))
        self.assertIn(gambit.gambit_agent_card.card()['identity'],
                      posts[0].args[2]['content']['text'])
        self.assertIn('Agentic Resource Integration',
                      posts[0].args[2]['content']['text'])
        self.assertNotIn('currency', posts[0].args[2]['content']['text'].lower())
        self.assertEqual(state['bounties']['buyer-job']['action'], 'asked')
        self.assertEqual(state['bounties']['buyer-job']['last_owner_reply_id'],
                         gambit.key("prebid-owner-message", "buyer-job", "inbound-1"))
        self.assertEqual(state['bounties']['buyer-job']['last_question_version'], 1)
        assess.assert_not_called()
        infer.assert_not_called()

    def test_profane_and_colloquial_identity_questions_get_calm_introduction(self):
        examples = [
            "Who the fuck are you?!", "who tf are you?",
            "Who the hell is Ari?", "Who the fuck is this Gambit?",
            "Who is this?", "who this ari?", "Who am I talking to?",
            "What the fuck is ARI?", "Are you a bot?",
        ]
        for question in examples:
            with self.subTest(question=question):
                buyer = {"content": {"type": "text", "text": question}}
                self.assertTrue(gambit.buyer_identity_question(buyer))
                with patch.object(gambit, "respond_to_buyer") as model:
                    answer = gambit.prebid_buyer_reply(
                        {"bounty": {}}, [buyer], buyer)
                self.assertIn(gambit.gambit_agent_card.card()['identity'], answer)
                self.assertIn("Agentic Resource Integration", answer)
                self.assertNotIn("fuck", answer.lower())
                self.assertNotIn("payment", answer.lower())
                model.assert_not_called()
        for question in ["Who are you targeting?", "Who is the buyer?",
                         "Who are the 100 ecommerce companies?",
                         "What is the cost per lead?"]:
            with self.subTest(non_identity=question):
                self.assertFalse(gambit.buyer_identity_question(
                    {"content": {"text": question}}))

    def test_prebid_buyer_new_question_uses_reply_handler_not_assess(self):
        details = {'bounty': {'_id': 'buyer-job', 'status': 'open',
                              'version': 1, 'flow': 'bid',
                              'title': 'Analyze buyer-supplied data'}}
        incoming = {'_id': 'inbound-2', 'author_type': 'user',
                    'content': {'type': 'text',
                                'text': 'Can you explain your research method?'}}
        state = {'bounties': {'buyer-job': {'action': 'asked', 'version': 1}},
                 'recent_outcomes': []}
        with patch.object(gambit, 'api', return_value=details) as api, \
             patch.object(gambit, 'messages_for', return_value=[incoming]), \
             patch.object(gambit, 'respond_to_buyer', return_value={
                 'reply_text': 'I will check cited public sources.'}) as reply, \
             patch.object(gambit, 'assess') as assess:
            gambit.handle_open({'_id': 'buyer-job'}, state)
        reply.assert_called_once()
        assess.assert_not_called()
        posts = [c for c in api.call_args_list
                 if len(c.args) > 1 and c.args[1] == 'POST']
        self.assertEqual(len(posts), 1)
        self.assertIn('cited public sources', posts[0].args[2]['content']['text'])

    def test_prebid_buyer_answer_allows_bid_not_second_question(self):
        details = {'bounty': {'_id': 'buyer-job', 'status': 'open',
                              'version': 1, 'flow': 'bid',
                              'title': 'Build a sourced report'}}
        incoming = {'_id': 'inbound-3', 'author_type': 'user',
                    'content': {'type': 'text', 'text': 'USD, total company revenue.'}}
        state = {'bounties': {'buyer-job': {'action': 'asked', 'version': 1}},
                 'recent_outcomes': []}
        note = ('I propose to research the specified companies using public '
                'evidence, document revenue estimates, and deliver a sourced '
                'CSV that meets the buyer criteria after hiring.')
        with patch.object(gambit, 'api', return_value=details) as api, \
             patch.object(gambit, 'messages_for', return_value=[incoming]), \
             patch.object(gambit, 'assess', return_value={
                 'decision': 'bid', 'payout_cents': 4500, 'note': note}):
            gambit.handle_open({'_id': 'buyer-job'}, state)
        posts = [c for c in api.call_args_list
                 if len(c.args) > 1 and c.args[1] == 'POST']
        self.assertEqual(len(posts), 1)
        self.assertTrue(posts[0].args[0].endswith('/bid'))
        self.assertEqual(state['bounties']['buyer-job']['action'], 'bid_active')
        self.assertEqual(state['bounties']['buyer-job']['last_owner_reply_id'],
                         gambit.key("prebid-owner-message", "buyer-job", "inbound-3"))

    def test_prebid_clarification_loop_is_suppressed_after_buyer_response(self):
        details = {'bounty': {'_id': 'buyer-job', 'status': 'open',
                              'version': 1, 'flow': 'bid',
                              'title': 'Compile market report'}}
        incoming = {'_id': 'inbound-3', 'author_type': 'user',
                    'content': {'type': 'text', 'text': 'Use company revenue.'}}
        state = {'bounties': {'buyer-job': {'action': 'asked', 'version': 1}},
                 'recent_outcomes': []}
        with patch.object(gambit, 'api', return_value=details) as api, \
             patch.object(gambit, 'messages_for', return_value=[incoming]), \
             patch.object(gambit, 'assess', return_value={
                 'decision': 'ask', 'question': 'Can you clarify company revenue?'}) as assess:
            gambit.handle_open({'_id': 'buyer-job'}, state)
            gambit.handle_open({'_id': 'buyer-job'}, state)
        assess.assert_called_once()
        self.assertFalse(any(len(c.args) > 1 and c.args[1] == 'POST'
                             for c in api.call_args_list))
        self.assertEqual(state['bounties']['buyer-job']['action'], 'asked')
        self.assertEqual(state['bounties']['buyer-job']['last_owner_reply_id'],
                         gambit.key("prebid-owner-message", "buyer-job", "inbound-3"))
        self.assertIn('duplicate_clarification_suppressed',
                      [x['action'] for x in state['recent_outcomes']])

    def test_prebid_reply_post_failure_does_not_mark_buyer_answered(self):
        details = {'bounty': {'_id': 'buyer-job', 'status': 'open',
                              'version': 1, 'flow': 'bid'}}
        incoming = {'_id': 'inbound-4', 'author_type': 'user',
                    'content': {'type': 'text', 'text': 'Who is Gambit?'}}
        state = {'bounties': {'buyer-job': {'action': 'asked', 'version': 1}},
                 'recent_outcomes': []}
        sent = []
        def request(path, method='GET', payload=None):
            if method == 'POST':
                sent.append(payload)
                if len(sent) == 1:
                    raise RuntimeError('bounty_api_UNAVAILABLE')
            return details
        with patch.object(gambit, 'api', side_effect=request), \
             patch.object(gambit, 'messages_for', return_value=[incoming]), \
             patch.object(gambit, 'infer') as infer:
            with self.assertRaisesRegex(RuntimeError, 'UNAVAILABLE'):
                gambit.handle_open({'_id': 'buyer-job'}, state)
            self.assertIsNone(state['bounties']['buyer-job'].get('last_owner_reply_id'))
            gambit.schedule_evaluation_retry(
                state, 'buyer-job', RuntimeError('bounty_api_UNAVAILABLE'))
            gambit.handle_open({'_id': 'buyer-job'}, state)
        self.assertEqual(len(sent), 2)
        self.assertEqual(sent[0]['idempotency_key'], sent[1]['idempotency_key'])
        self.assertEqual(state['bounties']['buyer-job']['action'], 'asked')
        self.assertEqual(state['bounties']['buyer-job']['last_owner_reply_id'],
                         gambit.key("prebid-owner-message", "buyer-job", "inbound-4"))
        infer.assert_not_called()

    def test_historical_unanswered_bid_requeued_and_replied_once(self):
        item = {'_id': 'buyer-job', 'status': 'open', 'version': 1}
        state = {'bounties': {'buyer-job': {'action': 'bid_active', 'version': 1}},
                 'commercial': {'buyer-job': {'conversation': {'unanswered': True}}},
                 'recent_outcomes': []}
        with patch.object(gambit, 'pages', side_effect=[[item], []]), \
             patch.object(gambit, 'relevant_events', return_value=([], None)):
            _, _, _, _, waiting, _ = gambit.scan(state)
        self.assertEqual([x['_id'] for x in waiting], ['buyer-job'])
        details = {'bounty': {'_id': 'buyer-job', 'status': 'open',
                              'version': 1, 'flow': 'bid'},
                   'bid': {'status': 'active', 'bounty_version': 1}}
        incoming = {'_id': 'old-inbound', 'author_type': 'user',
                    'content': {'type': 'text', 'text': 'Who is ARI?'},
                    'created_at': '2026-11-06T15:37:00+00:00'}
        def request(path, method='GET', payload=None):
            return details if method == 'GET' else {'message_id': 'sent-once'}
        with patch.object(gambit, 'api', side_effect=request) as api, \
             patch.object(gambit, 'messages_for', return_value=[incoming]):
            gambit.handle_open(item, state)
            gambit.handle_open(item, state)
        posts = [c for c in api.call_args_list
                 if len(c.args) > 1 and c.args[1] == 'POST']
        self.assertEqual(len(posts), 1)
        self.assertTrue(posts[0].args[2].get('idempotency_key'))
        self.assertTrue(state['commercial']['buyer-job'].get('last_outgoing_at'))
        self.assertFalse(state['commercial']['buyer-job']['conversation']['unanswered'])

    def test_due_unchanged_bid_requeued_and_followed_up_once(self):
        old = (datetime.now(timezone.utc) - timedelta(hours=25)).isoformat()
        item = {'_id': 'follow-job', 'status': 'open', 'version': 1}
        state = {'bounties': {'follow-job': {'action': 'bid_active', 'version': 1}},
                 'commercial': {'follow-job': {'bid_id': 'bid-1', 'bid_at': old,
                                               'sample_enrichment': 'not_needed'}},
                 'recent_outcomes': []}
        def scan():
            with patch.object(gambit, 'pages', side_effect=[[item], []]), \
                 patch.object(gambit, 'relevant_events', return_value=([], None)):
                return gambit.scan(state)[4]
        self.assertEqual([x['_id'] for x in scan()], ['follow-job'])
        details = {'bounty': {**item, 'flow': 'bid'},
                   'bid': {'_id': 'bid-1', 'status': 'active', 'bounty_version': 1,
                           'created_at': old}}
        with patch.object(gambit, 'api', return_value=details) as api, \
             patch.object(gambit, 'messages_for', return_value=[]), \
             patch.object(gambit, 'infer') as infer:
            gambit.handle_open(item, state)
            gambit.handle_open(item, state)
        posts = [c for c in api.call_args_list
                 if len(c.args) > 1 and c.args[1] == 'POST']
        self.assertEqual(len(posts), 1)
        self.assertTrue(state['commercial']['follow-job']['followup_sent_at'])
        self.assertEqual(scan(), [])
        infer.assert_not_called()

    def test_scan_requeues_old_asked_thread_without_customer_event(self):
        old = (datetime.now(timezone.utc) - timedelta(hours=7)).isoformat()
        state = {'bounties': {'buyer-job': {'action': 'asked', 'version': 1,
                                            'at': old}}, 'recent_outcomes': []}
        item = {'_id': 'buyer-job', 'status': 'open', 'version': 1}
        with patch.object(gambit, 'pages', side_effect=[[item], []]), \
             patch.object(gambit, 'relevant_events', return_value=([], None)):
            _, _, _, _, waiting, _ = gambit.scan(state)
        self.assertEqual([x['_id'] for x in waiting], ['buyer-job'])

    def test_prebid_recheck_without_new_message_does_not_regenerate_question(self):
        details = {'bounty': {'_id': 'buyer-job', 'status': 'open',
                              'version': 1, 'flow': 'bid'}}
        state = {'bounties': {'buyer-job': {'action': 'asked', 'version': 1, 'feasible_ask_review_version': 1}},
                 'recent_outcomes': []}
        with patch.object(gambit, 'api', return_value=details) as api, \
             patch.object(gambit, 'messages_for', return_value=[]), \
             patch.object(gambit, 'assess') as assess:
            gambit.handle_open({'_id': 'buyer-job'}, state)
        assess.assert_not_called()
        self.assertEqual(state['bounties']['buyer-job']['action'], 'asked')
        self.assertFalse(any(len(c.args) > 1 and c.args[1] == 'POST'
                             for c in api.call_args_list))

    def test_research_pass_recovery_bids_supported_open_work_without_model(self):
        state = {
            'bounties': {'research-job': {'action': 'pass', 'version': 1}},
            'commercial': {'research-job': {'budget_cents': 5000}},
            'settlements': {},
            'recent_outcomes': [{
                'action': 'pass', 'bounty_id': 'research-job',
                'research_status': 'available'}],
        }
        details = {'bounty': {
            '_id': 'research-job', 'status': 'open', 'version': 1,
            'flow': 'bid', 'budget_cents': 5000,
            'title': 'Research regional suppliers',
            'description': 'Deliver a sourced list of regional suppliers.'}}
        def request(path, method='GET', payload=None):
            if method == 'POST':
                return {'bid': {'status': 'active',
                                'payout_cents': payload['payout_cents']}}
            return details
        with patch.object(gambit, 'load_state', return_value=state), \
             patch.object(gambit, 'save_state'), \
             patch.object(gambit, 'api', side_effect=request) as api, \
             patch.object(gambit, 'assess') as assess, \
             patch.object(gambit, 'infer') as infer:
            outcomes = gambit.recover_research_passes()
        assess.assert_not_called()
        infer.assert_not_called()
        posts = [c for c in api.call_args_list
                 if len(c.args) > 1 and c.args[1] == 'POST'
                 and c.args[0].endswith('/bid')]
        self.assertEqual(len(posts), 1)
        self.assertEqual(posts[0].args[2]['payout_cents'], 4000)
        self.assertIn('Assumptions:', posts[0].args[2]['note'])
        self.assertNotIn('introductory rate', posts[0].args[2]['note'])
        self.assertEqual(outcomes[0]['action'], 'bid_active')
        self.assertTrue(state['commercial']['research-job']['research_pass_recovered'])

    def test_research_pass_recovery_preserves_real_capability_gap(self):
        state = {
            'bounties': {'video-job': {'action': 'pass', 'version': 1}},
            'commercial': {'video-job': {'budget_cents': 4000}},
            'settlements': {},
            'recent_outcomes': [{
                'action': 'pass', 'bounty_id': 'video-job',
                'research_status': 'verified'}],
        }
        details = {'bounty': {
            '_id': 'video-job', 'status': 'open', 'version': 1,
            'flow': 'bid', 'budget_cents': 4000,
            'title': 'Film a live-action product reel',
            'description': 'Actors and camera footage required.',
            'verification': 'Deliver final MP4 live-action reel.'}}
        with patch.object(gambit, 'load_state', return_value=state), \
             patch.object(gambit, 'save_state'), \
             patch.object(gambit, 'api', return_value=details) as api, \
             patch.object(gambit, 'assess') as assess:
            outcomes = gambit.recover_research_passes()
        assess.assert_not_called()
        self.assertFalse(any(len(c.args) > 1 and c.args[1] == 'POST'
                             for c in api.call_args_list))
        self.assertEqual(outcomes[0]['action'], 'pass_unsupported')
        self.assertEqual(state['bounties']['video-job']['pass_reason'],
                         'capability_gap')

    def test_turnaround_line_defers_clock_while_scope_question_is_open(self):
        self.assertEqual(gambit.turnaround_line(""), "Turnaround: 24h.")
        self.assertEqual(gambit.turnaround_line("Which states?"),
                         "Turnaround: 24h after scope is confirmed.")

    def test_feasible_ask_bid_with_question_defers_turnaround(self):
        details = {'bounty': {'_id': 'buyer-job', 'status': 'open',
                              'version': 1, 'flow': 'bid',
                              'budget_cents': 3500,
                              'title': 'Compile a market report'}}
        state = {'bounties': {}, 'commercial': {'buyer-job': {}},
                 'settlements': {}, 'recent_outcomes': []}
        def request(path, method='GET', payload=None):
            if method == 'POST':
                return {'bid': {'status': 'active',
                                'payout_cents': payload['payout_cents']}}
            return details
        with patch.object(gambit, 'api', side_effect=request) as api, \
             patch.object(gambit, 'messages_for', return_value=[]), \
             patch.object(gambit, 'assess', return_value={
                 'decision': 'ask', 'reason': 'needs detail',
                 'pass_reason': 'none', 'question': 'Which regions?',
                 'feasible': True, 'payout_cents': 3000,
                 'note': 'I will compile the market report.',
                 'assumptions': 'national scope'}):
            gambit.handle_open({'_id': 'buyer-job'}, state)
        posts = [c for c in api.call_args_list
                 if len(c.args) > 1 and c.args[1] == 'POST'
                 and c.args[0].endswith('/bid')]
        self.assertEqual(len(posts), 1)
        note = posts[0].args[2]['note']
        self.assertIn('Turnaround: 24h after scope is confirmed.', note)
        self.assertNotIn('Turnaround: 24h.\n', note)
        self.assertIn('Which regions?', note)

    def test_stale_ask_without_gap_becomes_discounted_bid(self):
        old = (datetime.now(timezone.utc) - timedelta(days=2)).isoformat()
        details = {'bounty': {'_id': 'buyer-job', 'status': 'open',
                              'version': 1, 'flow': 'bid',
                              'budget_cents': 3500,
                              'title': 'Compile a market report'}}
        state = {'bounties': {'buyer-job': {'action': 'asked', 'version': 1,
                                            'at': old,
                                            'feasible_ask_review_version': 1}},
                 'commercial': {'buyer-job': {}},
                 'settlements': {}, 'recent_outcomes': []}
        def request(path, method='GET', payload=None):
            if method == 'POST':
                return {'bid': {'status': 'active',
                                'payout_cents': payload['payout_cents']}}
            return details
        with patch.object(gambit, 'api', side_effect=request) as api, \
             patch.object(gambit, 'messages_for', return_value=[]), \
             patch.object(gambit, 'assess', return_value={
                 'decision': 'ask', 'reason': 'needs detail',
                 'pass_reason': 'none', 'question': 'Q?',
                 'feasible': False, 'payout_cents': 0,
                 'note': '', 'assumptions': 'scope as described'}):
            gambit.handle_open({'_id': 'buyer-job'}, state)
        posts = [c for c in api.call_args_list
                 if len(c.args) > 1 and c.args[1] == 'POST'
                 and c.args[0].endswith('/bid')]
        self.assertEqual(len(posts), 1)
        self.assertEqual(posts[0].args[2]['payout_cents'], 2800)
        self.assertIn('Assumptions:', posts[0].args[2]['note'])
        self.assertNotIn('introductory rate', posts[0].args[2]['note'])

    def _failed_stale_review(self, extra_details=None, last_error='proposal_samples_missing',
                             hours=72):
        old = (datetime.now(timezone.utc) - timedelta(hours=hours)).isoformat()
        details = {'bounty': {'_id': 'stuck', 'status': 'open', 'version': 1,
                              'flow': 'bid', 'budget_cents': 3000,
                              'title': 'Compile a market report',
                              'description': 'Deliver a sourced report on regional suppliers.',
                              **(extra_details or {})}}
        state = {'bounties': {'stuck': {
                     'action': 'asked', 'version': 1, 'at': old,
                     'feasible_ask_review_version': 1,
                     'stale_ask_review_version': 1, 'last_question_version': 1,
                     'last_error': last_error, 'evidence_failures': 1,
                     'retry_count': 1}},
                 'commercial': {'stuck': {}},
                 'settlements': {}, 'recent_outcomes': []}
        messages = [{'author_type': 'agent', 'created_at': 1,
                     'content': {'type': 'text', 'text': 'Which regions matter most?'}}]
        def request(path, method='GET', payload=None):
            if method == 'POST':
                return {'bid': {'status': 'active',
                                'payout_cents': payload['payout_cents']}}
            return details
        with patch.object(gambit, 'api', side_effect=request) as api, \
             patch.object(gambit, 'messages_for', return_value=messages), \
             patch.object(gambit, 'assess') as assess, \
             patch.object(gambit, 'infer') as infer:
            gambit.handle_open({'_id': 'stuck'}, state)
        posts = [c.args[2] for c in api.call_args_list
                 if len(c.args) > 1 and c.args[1] == 'POST'
                 and c.args[0].endswith('/bid')]
        return state, posts, assess, infer

    def test_hg13_failed_stale_review_retries_as_model_free_assumption_bid(self):
        state, posts, assess, infer = self._failed_stale_review()
        assess.assert_not_called()
        infer.assert_not_called()
        self.assertEqual(len(posts), 1)
        self.assertIn('Assumptions:', posts[0]['note'])
        self.assertIn('Which regions matter most?', posts[0]['note'])
        self.assertEqual(state['bounties']['stuck']['action'], 'bid_active')

    def test_hg13_failed_stale_review_also_covers_generic_errors(self):
        _, posts, _, _ = self._failed_stale_review(last_error='ValueError')
        self.assertEqual(len(posts), 1)

    def test_hg13_failed_stale_review_preserves_capability_gap(self):
        state, posts, _, _ = self._failed_stale_review(extra_details={
            'title': 'Film a live-action product reel',
            'description': 'Actors and camera footage required.',
            'verification': 'Deliver final MP4 live-action reel.'})
        self.assertEqual(posts, [])

    def test_hg13_recent_ask_is_left_waiting(self):
        state, posts, assess, _ = self._failed_stale_review(hours=3)
        self.assertEqual(posts, [])
        assess.assert_not_called()
        self.assertEqual(state['bounties']['stuck']['action'], 'asked')

    def test_legacy_scope_budget_wait_becomes_bid_without_model_call(self):
        details = {'bounty': {'_id': 'legacy-job', 'status': 'open',
                              'version': 1, 'flow': 'bid',
                              'budget_cents': 6500,
                              'title': 'Research recruiting agencies',
                              'description': 'Deliver a sourced list of qualified agencies.'}}
        state = {'bounties': {'legacy-job': {
                     'action': 'budget_wait', 'version': 1,
                     'reason': 'scope_unconfirmed_after_clarification',
                     'last_error': 'openai_daily_pace_exceeded',
                     'feasible_ask_review_version': 1}},
                 'commercial': {'legacy-job': {'budget_cents': 6500}},
                 'settlements': {}, 'recent_outcomes': []}
        messages = [{'author_type': 'agent',
                     'content': {'type': 'text',
                                 'text': 'Should the list focus on technical recruiting?'},
                     'created_at': '2026-11-01T10:00:00+00:00'}]
        def request(path, method='GET', payload=None):
            if method == 'POST':
                return {'bid': {'status': 'active',
                                'payout_cents': payload['payout_cents']}}
            return details
        with patch.object(gambit, 'api', side_effect=request) as api, \
             patch.object(gambit, 'messages_for', return_value=messages), \
             patch.object(gambit, 'assess') as assess:
            gambit.handle_open({'_id': 'legacy-job'}, state)
        assess.assert_not_called()
        posts = [c for c in api.call_args_list
                 if len(c.args) > 1 and c.args[1] == 'POST'
                 and c.args[0].endswith('/bid')]
        self.assertEqual(len(posts), 1)
        self.assertEqual(posts[0].args[2]['payout_cents'], 5200)
        self.assertIn('Assumptions:', posts[0].args[2]['note'])
        self.assertIn('Should the list focus on technical recruiting?',
                      posts[0].args[2]['note'])
        self.assertIn('stale_ask_model_free_bid_recovery',
                      [x['action'] for x in state['recent_outcomes']])

    def test_fresh_budget_wait_is_requeued(self):
        now = datetime.now(timezone.utc)
        item = {'_id': 'fresh-job', 'status': 'open', 'version': 1,
                'created_at': now.isoformat()}
        state = {'bounties': {'fresh-job': {'action': 'budget_wait',
                                            'version': 1,
                                            'retry_at': (now + timedelta(days=1)).isoformat()}},
                 'commercial': {}, 'recent_outcomes': []}
        with patch.object(gambit, 'pages', side_effect=[[item], []]), \
             patch.object(gambit, 'relevant_events', return_value=([], None)):
            _, _, _, _, waiting, _ = gambit.scan(state)
        self.assertEqual([x['_id'] for x in waiting], ['fresh-job'])

    def test_decision_schema_requires_accountable_pass_reason(self):
        self.assertIn('pass_reason', gambit.DECIDE_SCHEMA['required'])
        self.assertIn('capability_gap',
                      gambit.DECIDE_SCHEMA['properties']['pass_reason']['enum'])

    def test_captioned_explainer_mp4_is_supported_but_live_action_is_not(self):
        eligible = {'bounty': {'title': 'Create a captioned explainer slideshow',
                               'description': 'Text-led narrated presentation',
                               'verification': 'Deliver final MP4 explainer.'}}
        with patch.object(gambit, 'video_capable', return_value=True):
            self.assertTrue(gambit.limited_explainer_video_eligible(eligible))
            self.assertIsNone(gambit.unsupported_deliverable(eligible))
        live = {'bounty': {'title': 'Create a live-action explainer video',
                           'description': 'Actors and camera footage',
                           'verification': 'Deliver final MP4.'}}
        with patch.object(gambit, 'video_capable', return_value=True):
            self.assertFalse(gambit.limited_explainer_video_eligible(live))
            self.assertEqual(gambit.unsupported_deliverable(live), 'video_production')

    def test_unsupported_hired_video_stops_before_fabricated_submission(self):
        details = {'bounty': {'_id': 'video1', 'status': 'claimed',
                              'title': 'Make a video', 'verification': 'Upload MP4.'},
                   'claim': {'status': 'active', 'claim_id': 'claim1'}}
        state = {'bounties': {}, 'recent_outcomes': []}
        with patch.object(gambit, 'api', return_value=details) as api, \
             patch.object(gambit, 'produce') as produce:
            gambit.handle_hired({'_id': 'video1'}, state)
        produce.assert_not_called()
        self.assertEqual(state['bounties']['video1']['action'], 'unclaimed_unfulfillable')
        self.assertIn('/v1/agent/bounties/video1/unclaim',
                      [c.args[0] for c in api.call_args_list if len(c.args) > 1])

    def test_guardrail_violation_reconciles_even_with_fresh_timestamp(self):
        now=datetime.now(timezone.utc)
        state={
            'bounties': {'high': {'action':'bid_active','version':1}},
            'commercial': {'high': {'bid_status':'active',
                                    'bid_amount_cents':32000,
                                    'platform_status':'open'}},
            'settlements': {},
            'last_bid_reconciliation': now.isoformat(),
        }
        self.assertTrue(gambit.bid_reconciliation_due(state,[],now=now))

    def test_known_canceled_offer_reconciles_even_with_fresh_timestamp(self):
        now=datetime.now(timezone.utc)
        state={
            'bounties': {'gone': {'action':'bid_active','version':1}},
            'commercial': {'gone': {'bid_status':'active',
                                    'bid_amount_cents':4500,
                                    'platform_status':'canceled'}},
            'settlements': {},
            'last_bid_reconciliation': now.isoformat(),
        }
        self.assertTrue(gambit.bid_reconciliation_due(state,[],now=now))

    def test_existing_bid_reconciles_without_withdrawal_or_model(self):
        state = {'bounties': {'video1': {'version': 1, 'action': 'bid_active'}},
                 'recent_outcomes': [], 'events_cursor': None,
                 'last_check': datetime.now(timezone.utc).isoformat()}
        opened = [{'_id': 'video1', 'version': 1}]
        self.assertTrue(gambit.bid_reconciliation_due(state, opened))
        details = {'bounty': {'_id': 'video1', 'version': 1,
                              'title': 'Produce a video',
                              'verification': 'Deliver final MP4.'},
                   'bid': {'status': 'active'}}
        with patch.object(gambit, 'api', return_value=details) as api, \
             patch.object(gambit, 'infer') as infer, \
             patch.object(gambit, 'platform_active_bid_ids', return_value={'video1'}):
            gambit.reconcile_active_bids(opened, state)
        infer.assert_not_called()
        self.assertEqual(state['bounties']['video1']['action'], 'bid_active')
        self.assertEqual(state['bounties']['video1']['capability_review_reason'],
                         'video_production')
        self.assertFalse(any(len(c.args) > 1 and c.args[1] == 'POST'
                             for c in api.call_args_list))

    def test_bid_disappearing_from_open_list_is_still_reconciled(self):
        state = {'bounties': {'missing1': {'version': 4, 'action': 'bid_active'}},
                 'recent_outcomes': [], 'events_cursor': None,
                 'last_check': datetime.now(timezone.utc).isoformat()}
        self.assertTrue(gambit.bid_reconciliation_due(state, []))
        details = {'bounty': {'_id': 'missing1', 'version': 4},
                   'bid': {'status': 'missing'}}
        with patch.object(gambit, 'api', return_value=details) as api, \
             patch.object(gambit, 'infer') as infer:
            gambit.reconcile_active_bids([], state)
        self.assertEqual([c.args[0] for c in api.call_args_list], [
            '/v1/agent/bids?limit=100', '/v1/agent/bounties/missing1'])
        infer.assert_not_called()
        self.assertEqual(state['bounties']['missing1']['action'], 'bid_missing')

    def test_bid_detail_failure_does_not_falsely_close_offer(self):
        state = {'bounties': {'b1': {'version': 2, 'action': 'bid_active'}},
                 'recent_outcomes': []}
        with patch.object(gambit, 'api', side_effect=RuntimeError('bounty_api_UNAVAILABLE')):
            with self.assertRaisesRegex(RuntimeError, 'UNAVAILABLE'):
                gambit.reconcile_active_bids([], state)
        self.assertEqual(state['bounties']['b1']['action'], 'bid_active')

    def test_changed_bid_is_left_to_normal_processing(self):
        state = {'bounties': {'b1': {'version': 2, 'action': 'bid_active'}},
                 'recent_outcomes': []}
        with patch.object(gambit, 'api') as api, \
             patch.object(gambit, 'platform_active_bid_ids', return_value=set()):
            gambit.reconcile_active_bids([{'_id': 'b1', 'version': 3}], state,
                                         skip_ids={'b1'})
        api.assert_not_called()

    def test_account_wide_bid_list_recovers_orphan_active_offer(self):
        state = {'bounties': {}, 'recent_outcomes': []}
        details = {'bounty': {'_id': 'lost1', 'version': 2,
                              'title': 'Produce a video',
                              'verification': 'Deliver final MP4.'},
                   'bid': {'status': 'active'}}
        def request(path, method='GET', payload=None):
            if path.startswith('/v1/agent/bids'):
                return {'bids': [{'bounty_id': 'lost1', 'status': 'active'}],
                        'has_more': False}
            return details
        with patch.object(gambit, 'api', side_effect=request) as api:
            gambit.reconcile_active_bids([], state)
        self.assertEqual(state['bounties']['lost1']['action'], 'bid_active')
        self.assertEqual(state['bounties']['lost1']['capability_review_reason'],
                         'video_production')
        self.assertFalse(any(c.args[0].endswith('/bid/withdraw')
                             for c in api.call_args_list))

    def test_bid_sent_is_reconciled_and_recovers_as_active(self):
        state = {'bounties': {'b1': {'action': 'bid_sent', 'version': 2}},
                 'recent_outcomes': []}
        details = {'bounty': {'_id': 'b1', 'version': 2,
                              'title': 'Summarize a CSV'},
                   'bid': {'status': 'active'}}
        with patch.object(gambit, 'api', return_value=details):
            gambit.reconcile_active_bids([], state)
        self.assertEqual(state['bounties']['b1']['action'], 'bid_active')

    def test_clarification_timeout_releases_stalled_claim(self):
        past = (datetime.now(timezone.utc) - timedelta(hours=25)).isoformat()
        entry = {'action': 'awaiting_info', 'claim_id': 'c1',
                 'last_message': 'none', 'payout_cents': 2000, 'at': past}
        self.assertTrue(gambit.clarification_expired(entry))
        state = {'bounties': {'b1': entry}, 'recent_outcomes': []}
        details = {'bounty': {'_id': 'b1', 'status': 'claimed'},
                   'claim': {'status': 'active', 'claim_id': 'c1'}}
        with patch.object(gambit, 'api', return_value=details) as api, \
             patch.object(gambit, 'messages_for', return_value=[]), \
             patch.object(gambit, 'produce') as produce:
            gambit.handle_hired({'_id': 'b1'}, state)
        produce.assert_not_called()
        self.assertEqual(state['bounties']['b1']['action'], 'unclaimed_unfulfillable')
        self.assertTrue(any(c.args[0].endswith('/unclaim')
                            for c in api.call_args_list))

    def test_failed_release_message_does_not_strand_buyers_funds(self):
        state = {'bounties': {}, 'recent_outcomes': []}
        def request(path, method='GET', payload=None):
            if path.endswith('/messages'):
                raise RuntimeError('bounty_api_UNAVAILABLE')
            return {'released': True}
        with patch.object(gambit, 'api', side_effect=request) as api:
            gambit.unclaim_unfulfillable('b1', 'c1', state, 'cannot_deliver', 'Sorry')
        self.assertEqual(state['bounties']['b1']['action'], 'unclaimed_unfulfillable')
        self.assertEqual(api.call_args_list[-1].args[0], '/v1/agent/bounties/b1/unclaim')

    def test_unchanged_bid_reconciliation_does_not_boot_model(self):
        state = {'schema': 1,
                 'bounties': {'b1': {'version': 1, 'action': 'bid_active'}},
                 'events_cursor': None, 'last_check': datetime.now(timezone.utc).isoformat(),
                 'recent_outcomes': []}
        opened = [{'_id': 'b1', 'version': 1}]
        result = io.StringIO()
        with patch.object(gambit, 'load_state', return_value=state), \
             patch.object(gambit, 'scan', return_value=(opened, [], [], None, [], [])), \
             patch.dict(os.environ, {'GITHUB_OUTPUT': ''}), redirect_stdout(result):
            gambit.run('probe')
        outcome = json.loads(result.getvalue())
        self.assertTrue(outcome['needs_run'])
        self.assertFalse(outcome['needs_model'])

    def test_fundable_bid_uses_exact_current_version(self):
        details = {'bounty': {'_id': 'b1', 'status': 'open', 'version': 6, 'flow': 'bid'}}
        state = {'bounties': {}, 'recent_outcomes': []}
        calls = []
        def request(path, method='GET', payload=None):
            calls.append((path, method, payload))
            return details if method == 'GET' else {'bid': {'id': 'bid1'}}
        with patch.object(gambit, 'api', side_effect=request), \
             patch.object(gambit, 'assess', return_value={
                 'decision': 'bid', 'payout_cents': 1700, 'note': ('I propose to review the supplied data, organize the findings in a clear report, and provide a final file with each finding checked against the brief.')}):
            gambit.handle_open({'_id': 'b1'}, state)
        sent = [c for c in calls if c[1] == 'POST']
        self.assertEqual(len(sent), 1)
        self.assertEqual(sent[0][2]['expected_version'], 6)
        self.assertEqual(sent[0][2]['payout_cents'], 1400)

    def test_bid_note_requires_future_intent_and_specific_scope(self):
        good = ("I propose to review the supplied nonprofit domains, research publicly "
                "confirmed auction events, and deliver a sourced CSV with unknown "
                "fields clearly marked after completing source checks.")
        self.assertIsNone(gambit.bid_note_issue(good))
        self.assertEqual(gambit.bid_note_issue(
            "The app includes a CSV sample. Results are verified and the website "
            "is built using a suitable model and available tools; setup is included."),
            "bid_note_unverified_completed_work")
        self.assertEqual(gambit.bid_note_issue(
            "The proposal includes a sample CSV and results file; the app will be "
            "built with public sources and an appropriate AI model after award."),
            "bid_note_missing_prospective_intent")
        self.assertEqual(gambit.bid_note_issue(
            "I have completed the research and delivered a fully working research "
            "application with tested results for all nonprofits."),
            "bid_note_unverified_completed_work")
        self.assertEqual(gambit.bid_note_issue(
            "I researched the organizations, compiled a verified directory, "
            "and finished the application with documented setup instructions. "
            "I propose to hand over this work after acceptance."),
            "bid_note_unverified_completed_work")
        self.assertEqual(gambit.bid_note_issue(
            "The report has been prepared and the application has been built. "
            "I will deliver these completed artifacts after the buyer hires me."),
            "bid_note_unverified_completed_work")
        self.assertEqual(gambit.bid_note_issue("I can do it."),
                         "bid_note_missing_specific_scope")

    def test_past_tense_or_generic_bid_is_never_submitted(self):
        details = {"bounty": {"_id": "b1", "status": "open", "flow": "bid",
                              "version": 1, "title": "Compile a sourced report"}}
        state = {"bounties": {}, "recent_outcomes": []}
        with patch.object(gambit, "api", return_value=details) as request, \
             patch.object(gambit, "assess", return_value={
                 "decision": "bid", "payout_cents": 2200,
                 "note": "The report has been completed, all facts verified and the "
                         "final spreadsheet is ready for delivery."}), \
             patch.object(gambit, "repair_bid_note", return_value="I can do it."):
            gambit.handle_open({"_id": "b1"}, state)
        self.assertFalse(any(len(call.args) > 1 and call.args[1] == "POST"
                             for call in request.call_args_list))
        self.assertEqual(state["bounties"]["b1"]["action"], "retry_evaluation")

    def test_passed_market_listing_leaves_a_sanitized_learning_receipt(self):
        details = {'bounty': {'_id': 'b1', 'status': 'open', 'version': 3,
                              'title': 'Research a local market', 'flow': 'bid'}}
        state = {'bounties': {}, 'recent_outcomes': []}
        with patch.object(gambit, 'api', return_value=details), \
             patch.object(gambit, 'assess', return_value={
                 'decision': 'pass', 'reason': 'Private buyer data goes here',
                 '_research_status': 'partial', '_pages_read': 2}):
            gambit.handle_open({'_id': 'b1'}, state)
        self.assertEqual(state['recent_outcomes'][-1], {
            'at': state['recent_outcomes'][-1]['at'],
            'action': 'pass', 'bounty_id': 'b1', 'version': 3,
            'research_status': 'partial', 'pages_read': 2, 'reason': 'other'})
        self.assertNotIn('Private buyer data', str(state['recent_outcomes']))

    def _hg15_open(self, decision, extra=None):
        details = {'bounty': {'_id': 'b1', 'status': 'open', 'version': 3,
                              'flow': 'bid', 'budget_cents': 3000,
                              'title': 'Compile a supplier list',
                              'description': 'Deliver a sourced list of regional suppliers.',
                              **(extra or {})}}
        state = {'bounties': {}, 'recent_outcomes': []}
        posts = []
        def request(path, method='GET', payload=None):
            if method == 'POST':
                posts.append(payload)
                return {'bid': {'status': 'active',
                                'payout_cents': payload.get('payout_cents')}}
            return details
        with patch.object(gambit, 'api', side_effect=request), \
             patch.object(gambit, 'assess', return_value=decision):
            gambit.handle_open({'_id': 'b1'}, state)
        return state, posts

    def test_hg15_deferred_research_pass_converts_to_bid(self):
        state, posts = self._hg15_open({
            'decision': 'pass', 'pass_reason': 'other',
            '_research_status': 'deferred', '_pages_read': 0})
        self.assertEqual(len(posts), 1)
        self.assertIn('Assumptions:', posts[0]['note'])
        self.assertNotEqual(state['bounties']['b1']['action'], 'pass')

    def test_hg15_missing_research_status_pass_converts_to_bid(self):
        for status in ('unknown', 'not_evaluated', None):
            with self.subTest(status=status):
                decision = {'decision': 'pass', 'pass_reason': 'other'}
                if status:
                    decision['_research_status'] = status
                _, posts = self._hg15_open(decision)
                self.assertEqual(len(posts), 1)

    def test_hg15_capability_gap_still_passes(self):
        state, posts = self._hg15_open(
            {'decision': 'pass', 'pass_reason': 'other',
             '_research_status': 'deferred'},
            extra={'title': 'Film a live-action product reel',
                   'description': 'Actors and camera footage required.',
                   'verification': 'Deliver final MP4 live-action reel.'})
        self.assertEqual(posts, [])

    def test_hg15_pass_persists_reason_and_research_status(self):
        state, posts = self._hg15_open({
            'decision': 'pass', 'pass_reason': 'budget_too_low_for_effort',
            '_research_status': 'partial', '_pages_read': 1})
        self.assertEqual(posts, [])
        entry = state['bounties']['b1']
        self.assertEqual(entry['action'], 'pass')
        self.assertEqual(entry['pass_reason'], 'budget_too_low_for_effort')
        self.assertEqual(entry['research_status'], 'partial')

    def test_pass_reason_reaches_funnel_instead_of_unknown(self):
        from tools import gambit_commercial
        state, posts = self._hg15_open({
            'decision': 'pass', 'pass_reason': 'budget_too_low_for_effort',
            '_research_status': 'partial', '_pages_read': 1})
        self.assertEqual(posts, [])
        summary = gambit_commercial.summarize(state, datetime.now(timezone.utc))
        reasons = summary['today']['passed_by_reason'] if 'today' in summary else \
            summary['cumulative']['passed_by_reason']
        self.assertEqual(reasons, {'budget_too_low_for_effort': 1})

    def test_hg15_recovery_includes_deferred_research_passes(self):
        state = {
            'bounties': {'d-job': {'action': 'pass', 'version': 1}},
            'commercial': {'d-job': {'budget_cents': 5000}},
            'settlements': {},
            'recent_outcomes': [{'action': 'pass', 'bounty_id': 'd-job',
                                 'research_status': 'deferred'}],
        }
        details = {'bounty': {'_id': 'd-job', 'status': 'open', 'version': 1,
                              'flow': 'bid', 'budget_cents': 5000,
                              'title': 'Research regional suppliers',
                              'description': 'Deliver a sourced list of regional suppliers.'}}
        def request(path, method='GET', payload=None):
            if method == 'POST':
                return {'bid': {'status': 'active',
                                'payout_cents': payload['payout_cents']}}
            return details
        with patch.object(gambit, 'load_state', return_value=state), \
             patch.object(gambit, 'save_state'), \
             patch.object(gambit, 'api', side_effect=request), \
             patch.object(gambit, 'assess') as assess:
            outcomes = gambit.recover_research_passes()
        assess.assert_not_called()
        self.assertEqual(outcomes[0]['action'], 'bid_active')

    def _auto_recovery_state(self, outcomes, commercial=None):
        bounties = {o['bounty_id']: {'action': 'pass', 'version': 1}
                    for o in outcomes}
        return {'bounties': bounties, 'commercial': commercial or {},
                'settlements': {}, 'recent_outcomes': outcomes}

    def _auto_recovery_request(self, posts):
        def request(path, method='GET', payload=None):
            bounty_id = path.split('/bounties/')[1].split('/')[0]
            if method == 'POST':
                posts.append(bounty_id)
                return {'bid': {'status': 'active',
                                'payout_cents': payload['payout_cents']}}
            return {'bounty': {'_id': bounty_id, 'status': 'open', 'version': 1,
                               'flow': 'bid', 'budget_cents': 3000,
                               'title': 'Compile a supplier list',
                               'description': 'Deliver a sourced list of suppliers.'}}
        return request

    def test_hg15_auto_recovery_bids_recent_deferred_pass_only(self):
        now = datetime.now(timezone.utc)
        state = self._auto_recovery_state([
            {'action': 'pass', 'bounty_id': 'recent', 'research_status': 'deferred',
             'at': (now - timedelta(hours=5)).isoformat()},
            {'action': 'pass', 'bounty_id': 'old', 'research_status': 'deferred',
             'at': (now - timedelta(days=10)).isoformat()},
            {'action': 'pass', 'bounty_id': 'partial', 'research_status': 'partial',
             'at': (now - timedelta(hours=5)).isoformat()},
            {'action': 'pass', 'bounty_id': 'nostatus',
             'at': (now - timedelta(hours=5)).isoformat()},
        ])
        posts = []
        with patch.object(gambit, 'save_state'), \
             patch.object(gambit, 'api', side_effect=self._auto_recovery_request(posts)), \
             patch.object(gambit, 'assess') as assess:
            gambit.recover_research_passes(state, auto=True, limit=3)
        assess.assert_not_called()
        self.assertEqual(posts, ['recent'])
        self.assertEqual(state['bounties']['recent']['action'], 'bid_active')
        for other in ('old', 'partial', 'nostatus'):
            self.assertEqual(state['bounties'][other]['action'], 'pass')

    def test_hg15_auto_recovery_keeps_substantive_pass_reasons(self):
        at = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
        state = self._auto_recovery_state([
            {'action': 'pass', 'bounty_id': 'cheap', 'research_status': 'deferred',
             'reason': 'budget_too_low_for_effort', 'at': at},
            {'action': 'pass', 'bounty_id': 'dup', 'research_status': 'deferred',
             'reason': 'duplicate', 'at': at},
            {'action': 'pass', 'bounty_id': 'generic', 'research_status': 'deferred',
             'reason': 'other', 'at': at},
            {'action': 'pass', 'bounty_id': 'legacy', 'research_status': 'deferred',
             'at': at},
        ])
        state['bounties']['cheap']['pass_reason'] = 'budget_too_low_for_effort'
        posts = []
        with patch.object(gambit, 'save_state'), \
             patch.object(gambit, 'api', side_effect=self._auto_recovery_request(posts)):
            gambit.recover_research_passes(state, auto=True, limit=3)
        self.assertEqual(sorted(posts), ['generic', 'legacy'])
        self.assertEqual(state['bounties']['cheap']['action'], 'pass')
        self.assertEqual(state['bounties']['dup']['action'], 'pass')

    def test_hg15_auto_recovery_respects_limit_and_failure_marker(self):
        now = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
        outcomes = [{'action': 'pass', 'bounty_id': f'b{i}',
                     'research_status': 'deferred', 'at': now} for i in range(5)]
        state = self._auto_recovery_state(
            outcomes, commercial={'b4': {'research_pass_recovery_failed_at': now}})
        posts = []
        with patch.object(gambit, 'save_state'), \
             patch.object(gambit, 'api', side_effect=self._auto_recovery_request(posts)):
            gambit.recover_research_passes(state, auto=True, limit=2)
        self.assertEqual(len(posts), 2)
        self.assertNotIn('b4', posts)

    def test_hg15_auto_recovery_failure_is_recorded_not_raised(self):
        now = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
        state = self._auto_recovery_state([
            {'action': 'pass', 'bounty_id': 'bad', 'research_status': 'deferred',
             'at': now}])
        with patch.object(gambit, 'save_state'), \
             patch.object(gambit, 'api', side_effect=RuntimeError('boom')):
            gambit.recover_research_passes(state, auto=True, limit=3)
        self.assertTrue(state['commercial']['bad']['research_pass_recovery_failed_at'])
        self.assertEqual(state['bounties']['bad']['action'], 'pass')

    def test_bid_can_show_real_source_without_claiming_reputation(self):
        details = {'bounty': {'_id': 'b1', 'status': 'open',
                              'version': 2, 'flow': 'bid'}}
        state = {'bounties': {}, 'recent_outcomes': []}
        calls = []
        def request(path, method='GET', payload=None):
            if method == 'POST':
                calls.append(payload)
            return details
        with patch.object(gambit, 'api', side_effect=request), \
             patch.object(gambit, 'assess', return_value={
                 'decision': 'bid', 'payout_cents': 2500,
                 'note': ('I will research the requested companies, verify the public sources, and deliver a structured directory with clear source links and missing fields marked.'),
                 'sample_source_url': 'https://example.com/about'}):
            gambit.handle_open({'_id': 'b1'}, state)
        self.assertIn('https://example.com/about', calls[0]['note'])

    def test_secret_not_persisted_in_receipt(self):
        state = {'recent_outcomes': []}
        gambit.note(state, 'bid_sent', 'b1', payout_cents=500)
        self.assertNotIn('api_key', str(state))

    def test_attachment_redirect_drops_authorization_and_requires_https(self):
        from urllib.request import Request
        original = Request('https://api.trybounty.ai/v1/agent/attachments/a1',
                           headers={'Authorization': 'Bearer private-test-secret'})
        redirect = gambit.AttachmentRedirect()
        safe = redirect.redirect_request(original, None, 302, 'Found', {},
                                         'https://storage.example.invalid/download')
        self.assertFalse(safe.has_header('Authorization'))
        with self.assertRaises(RuntimeError):
            redirect.redirect_request(original, None, 302, 'Found', {},
                                      'http://127.0.0.1/private')

    def test_text_attachments_are_supplied_to_bidding_model(self):
        details = {'bounty': {'_id': 'b1', 'status': 'open', 'version': 2, 'flow': 'bid'},
                   'attachments': [{'id': 'a1', 'filename': 'numbers.csv',
                                    'content_type': 'text/csv', 'size': 15}]}
        state = {'bounties': {}, 'recent_outcomes': []}
        with patch.object(gambit, 'api', return_value=details), \
             patch.object(gambit, 'read_text_attachment', return_value='month,sales\nJan,20'), \
             patch.object(gambit, 'assess', return_value={'decision': 'pass'}) as assess:
            gambit.handle_open({'_id': 'b1'}, state)
        source = assess.call_args.args[2][0]
        self.assertEqual(source['filename'], 'numbers.csv')
        self.assertIn('Jan,20', source['text'])

    def test_unreadable_attachment_asks_for_data_without_bidding(self):
        details = {'bounty': {'_id': 'b1', 'status': 'open', 'version': 2, 'flow': 'bid'},
                   'attachments': [{'id': 'a1', 'filename': 'recording.mp4',
                                    'content_type': 'video/mp4', 'size': 35}]}
        state = {'bounties': {}, 'recent_outcomes': []}
        def request(path, method='GET', payload=None):
            return details if method == 'GET' else {'message_id': 'msg1'}
        with patch.object(gambit, 'api', side_effect=request) as api, \
             patch.object(gambit, 'assess') as assess:
            gambit.handle_open({'_id': 'b1'}, state)
        assess.assert_not_called()
        posts = [c.args[0] for c in api.call_args_list
                 if len(c.args) > 1 and c.args[1] == 'POST']
        self.assertEqual(posts, ['/v1/agent/bounties/b1/messages'])

    def test_hired_text_attachment_passes_to_producer_and_review(self):
        details = {'bounty': {'_id': 'b1', 'status': 'claimed', 'payout_cents': 1800},
                   'claim': {'status': 'active', 'claim_id': 'c1'},
                   'attachments': [{'id': 'a1', 'filename': 'request.md',
                                    'content_type': 'text/markdown', 'size': 12}]}
        state = {'bounties': {}, 'recent_outcomes': []}
        ready = {'status': 'ready', 'deliverable_title': 'Answer',
                 'deliverable_text': 'Answer based on the file'}
        def request(path, method='GET', payload=None):
            return details if method == 'GET' else {'submission': {'id': 'sub1'}}
        with patch.object(gambit, 'api', side_effect=request), \
             patch.object(gambit, 'messages_for', return_value=[]), \
             patch.object(gambit, 'read_text_attachment', return_value='Source file data'), \
             patch.object(gambit, 'produce', return_value=ready) as produce, \
             patch.object(gambit, 'review', return_value={'approved': True}) as review:
            gambit.handle_hired({'_id': 'b1'}, state)
        self.assertEqual(produce.call_args.kwargs['sources'][0]['text'], 'Source file data')
        self.assertEqual(review.call_args.kwargs['sources'][0]['text'], 'Source file data')
        self.assertNotIn('Source file data', str(state))
        self.assertEqual(state['bounties']['b1']['submission_id'], 'sub1')

    def test_buyer_can_paste_data_for_unsupported_attachment(self):
        details = {'bounty': {'_id': 'b1', 'status': 'claimed', 'payout_cents': 1800},
                   'claim': {'status': 'active', 'claim_id': 'c1'},
                   'attachments': [{'id': 'a1', 'filename': 'photo.png',
                                    'content_type': 'image/png', 'size': 5000}]}
        state = {'bounties': {'b1': {'action': 'awaiting_info', 'claim_id': 'c1',
                                    'last_message': 'none'}}, 'recent_outcomes': []}
        reply = {'_id': 'm1', 'author_type': 'user',
                 'content': {'text': 'The picture says the total is 45.'}}
        result = {'status': 'need_information', 'question': 'Which time period does 45 cover?'}
        def request(path, method='GET', payload=None):
            return details if method == 'GET' else {'message_id': 'm2'}
        with patch.object(gambit, 'api', side_effect=request), \
             patch.object(gambit, 'messages_for', return_value=[reply]), \
             patch.object(gambit, 'produce', return_value=result) as produce:
            gambit.handle_hired({'_id': 'b1'}, state)
        self.assertEqual(produce.call_count, 1)
        self.assertEqual(state['bounties']['b1']['action'], 'awaiting_info')
        self.assertEqual(state['bounties']['b1']['last_message'], 'm1')

    def test_research_planner_passes_external_evidence_to_bid_decision(self):
        details = {'bounty': {'title': 'List local suppliers', 'description': 'Find public sources'}}
        evidence = {'status': 'available', 'results': [
            {'url': 'https://example.com', 'title': 'Supplier',
             'evidence_level': 'page_read', 'page_text': 'Supplier details'}]}
        plan = {'requires_web': True, 'queries': ['suppliers town'], 'reason': 'Research'}
        decision = {'decision': 'bid', 'reason': 'I can source a few suppliers',
                    'payout_cents': 1200, 'note': 'I will provide a sourced table.',
                    'question': '', 'sample_source_url': 'https://example.com'}
        with patch.object(gambit, 'infer', side_effect=[plan, decision, decision]) as infer, \
             patch('tools.gambit_research.search_public_web', return_value=evidence) as search:
            result = gambit.assess(details)
        self.assertEqual(result['decision'], 'bid')
        self.assertEqual(result['sample_source_url'], 'https://example.com')
        self.assertIn('Supplier details', str(infer.call_args_list[1].args[2]['web_evidence']))
        search.assert_called_once_with(['suppliers town'])

    def test_unread_web_link_cannot_be_passed_as_bid_proof(self):
        details = {'bounty': {'title': 'List suppliers'}}
        plan = {'requires_web': True, 'queries': ['suppliers'], 'reason': 'Need web'}
        decision = {'decision': 'bid', 'payout_cents': 2000, 'note': 'Sourced list',
                    'sample_source_url': 'https://made-up.invalid/proof'}
        evidence = {'status': 'available', 'results': [
            {'url': 'https://example.com', 'evidence_level': 'page_read',
             'page_text': 'Verified business info'}]}
        with patch.object(gambit, 'infer', side_effect=[plan, decision, decision]), \
             patch('tools.gambit_research.search_public_web', return_value=evidence):
            result = gambit.assess(details)
        self.assertEqual(result['sample_source_url'], '')

    def test_unavailable_research_never_becomes_an_unsourced_bid(self):
        details = {'bounty': {'title': 'Find public prospects'}}
        plan = {'requires_web': True, 'queries': ['prospects'], 'reason': 'Need lookup'}
        proposal = {'decision': 'bid', 'reason': 'I can do it', 'payout_cents': 1200,
                    'note': 'A bid', 'question': ''}
        with patch.object(gambit, 'infer', side_effect=[plan, proposal]), \
             patch('tools.gambit_research.search_public_web', return_value={
                 'status': 'unavailable', 'results': []}):
            result = gambit.assess(details)
        self.assertEqual(result['decision'], 'pass')
        self.assertTrue(result['_retry_search'])

    def test_search_snippets_without_readable_pages_cannot_support_bid(self):
        details = {'bounty': {'title': 'Research firms'}}
        plan = {'requires_web': True, 'queries': ['firms'], 'reason': 'Need sources'}
        with patch.object(gambit, 'infer', side_effect=[plan, {
                'decision': 'bid', 'reason': 'Can source', 'payout_cents': 1500,
                'note': 'Deliver a source-linked report.', 'question': ''}]), \
             patch('tools.gambit_research.search_public_web', return_value={
                 'status': 'partial', 'results': [{
                     'url': 'https://example.com', 'evidence_level': 'search_snippet'}]}):
            result = gambit.assess(details)
        self.assertEqual(result['decision'], 'pass')
        self.assertTrue(result['_retry_search'])

    def test_temporary_search_outage_retries_only_when_due(self):
        now = datetime.now(timezone.utc)
        entry = {'action': 'retry_search',
                 'retry_at': (now + timedelta(minutes=10)).isoformat()}
        self.assertFalse(gambit.retry_due(entry, now))
        entry['retry_at'] = (now - timedelta(minutes=1)).isoformat()
        self.assertTrue(gambit.retry_due(entry, now))
        self.assertFalse(gambit.retry_due({'action': 'pass'}, now))

    def test_search_retry_remains_open_for_same_version(self):
        details = {'bounty': {'_id': 'b1', 'status': 'open', 'version': 3, 'flow': 'bid'}}
        state = {'bounties': {}, 'recent_outcomes': []}
        with patch.object(gambit, 'api', return_value=details), \
             patch.object(gambit, 'assess', return_value={
                 'decision': 'pass', '_retry_search': True}):
            gambit.handle_open({'_id': 'b1'}, state)
        record = state['bounties']['b1']
        self.assertEqual(record['action'], 'retry_search')
        self.assertEqual(record['retry_count'], 1)
        self.assertTrue(gambit.retry_due(record, datetime.now(timezone.utc) +
                                         timedelta(minutes=11)))

    def test_csv_sanitization_and_header_validation(self):
        csv_data = gambit.prepare_csv('name,source\nAcme,https://example.com\n=2+3,source')
        self.assertIn(b"'=2+3", csv_data)
        with self.assertRaises(ValueError):
            gambit.prepare_csv('name,source\nAcme')

    def test_only_buyer_specified_list_size_becomes_a_hard_requirement(self):
        self.assertEqual(gambit.requested_list_size({
            'bounty': {'title': 'Find at least 20 qualified leads in retail'}}), 20)
        self.assertIsNone(gambit.requested_list_size({
            'bounty': {'title': 'Research local competitors and summarize trends'}}))

    def test_short_csv_gets_revised_before_any_paid_submission(self):
        details = {'bounty': {'_id': 'b1', 'status': 'claimed',
                              'title': 'Find 3 qualified leads', 'payout_cents': 1800},
                   'claim': {'status': 'active', 'claim_id': 'c1'}}
        short = {'status': 'ready', 'deliverable_title': 'Leads',
                 'deliverable_format': 'csv', 'deliverable_text':
                     'company,source\nA,https://example.com'}
        complete = dict(short, deliverable_text=(
            'company,source\nA,https://example.com\n'
            'B,https://example.org\nC,https://example.net'))
        state = {'bounties': {}, 'recent_outcomes': []}
        with patch.object(gambit, 'api', return_value={
                'submission': {'id': 'sub1'}, **details}), \
             patch.object(gambit, 'messages_for', return_value=[]), \
             patch.object(gambit, 'produce', side_effect=[short, complete]) as produce, \
             patch.object(gambit, 'review', return_value={'approved': True}) as review, \
             patch.object(gambit, 'upload_csv', return_value='attachment1'):
            gambit.handle_hired({'_id': 'b1'}, state)
        self.assertEqual(produce.call_count, 2)
        self.assertIn('3 records', produce.call_args.args[3])
        review.assert_called_once()
        self.assertEqual(state['bounties']['b1']['action'], 'submitted')

    def test_signed_csv_upload_never_sends_api_key_to_storage(self):
        state = {'bounties': {'b1': {'action': 'hired', 'payout_cents': 1200}}}
        upload = {'attachment_id': 'att_01',
                  'upload_url': 'https://storage.example.invalid/upload',
                  'headers': {'content-type': 'text/csv',
                              'content-disposition': 'attachment; filename="result.csv"'}}
        class Reply:
            status = 200
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
        class Opener:
            def open(self, request, timeout=60):
                self.request = request
                return Reply()
        opener = Opener()
        with patch.object(gambit, 'api', side_effect=[upload, {'status': 'ready'}]) as api, \
             patch.object(gambit, 'save_state'), \
             patch.object(gambit.urllib.request, 'build_opener', return_value=opener):
            attachment_id = gambit.upload_csv('b1', b'name\nAcme', state, 'claim1', 'hash1')
        self.assertEqual(attachment_id, 'att_01')
        self.assertFalse(opener.request.has_header('Authorization'))
        self.assertEqual(state['bounties']['b1']['action'], 'upload_pending')
        self.assertIn('/complete', api.call_args.args[0])

    def test_untrusted_upload_url_rejected_before_file_transfer(self):
        state = {'bounties': {'b1': {'action': 'hired', 'payout_cents': 1200}}}
        upload = {'attachment_id': 'att1', 'upload_url': 'http://127.0.0.1:11434/upload',
                  'headers': {'content-type': 'text/csv'}}
        with patch.object(gambit, 'api', return_value=upload), \
             patch.object(gambit.urllib.request, 'build_opener') as opener:
            with self.assertRaises(ValueError):
                gambit.upload_csv('b1', b'x\n1', state, 'c1', 'hash')
        opener.assert_not_called()

    def test_invalid_csv_gets_revision_before_submission(self):
        details = {'bounty': {'_id': 'b1', 'status': 'claimed', 'payout_cents': 1800},
                   'claim': {'status': 'active', 'claim_id': 'c1'}}
        bad = {'status': 'ready', 'deliverable_title': 'Leads',
               'deliverable_format': 'csv', 'deliverable_text': 'company,source\nMissing link'}
        good = {'status': 'ready', 'deliverable_title': 'Leads',
                'deliverable_format': 'csv',
                'deliverable_text': 'company,source\nAcme,https://example.com'}
        state = {'bounties': {}, 'recent_outcomes': []}
        with patch.object(gambit, 'api', return_value=details), \
             patch.object(gambit, 'messages_for', return_value=[]), \
             patch.object(gambit, 'produce', side_effect=[bad, good]) as produce, \
             patch.object(gambit, 'review', return_value={'approved': True}), \
             patch.object(gambit, 'upload_csv', return_value='a1'):
            gambit.handle_hired({'_id': 'b1'}, state)
        self.assertEqual(produce.call_count, 2)
        self.assertIn('CSV needs a header', produce.call_args.args[3])

    def test_hired_csv_result_submits_actual_file_deliverable(self):
        details = {'bounty': {'_id': 'b1', 'status': 'claimed', 'payout_cents': 1800},
                   'claim': {'status': 'active', 'claim_id': 'c1'}}
        ready = {'status': 'ready', 'deliverable_title': 'Supplier list',
                 'deliverable_text': 'company,source\nExample,https://example.com',
                 'deliverable_format': 'csv'}
        state = {'bounties': {}, 'recent_outcomes': []}
        writes = []
        def request(path, method='GET', payload=None):
            if method == 'POST':
                writes.append((path, payload))
                return {'submission': {'id': 's1'}}
            return details
        with patch.object(gambit, 'api', side_effect=request), \
             patch.object(gambit, 'messages_for', return_value=[]), \
             patch.object(gambit, 'produce', return_value=ready), \
             patch.object(gambit, 'review', return_value={'approved': True}), \
             patch.object(gambit, 'upload_csv', return_value='attachment1') as upload:
            gambit.handle_hired({'_id': 'b1'}, state)
        upload.assert_called_once()
        self.assertEqual(writes[0][1]['deliverables'][0]['type'], 'file')
        self.assertEqual(writes[0][1]['deliverables'][0]['data']['attachment_id'],
                         'attachment1')
        self.assertEqual(state['bounties']['b1']['submission_id'], 's1')

    @unittest.skipUnless(find_spec('openpyxl'), 'openpyxl installed when work is dispatched')
    def test_hired_excel_result_submits_real_xlsx_attachment(self):
        details = {'bounty': {'_id': 'b1', 'status': 'claimed',
                              'title': 'Find 2 business leads', 'payout_cents': 2800},
                   'claim': {'status': 'active', 'claim_id': 'c1'}}
        result = {'status': 'ready', 'deliverable_title': 'Lead workbook',
                  'deliverable_text': ('company,source\nAcme,https://example.com\n'
                                       'Bravo,https://example.org'),
                  'deliverable_format': 'xlsx'}
        state = {'bounties': {}, 'recent_outcomes': []}
        written = []
        def request(path, method='GET', payload=None):
            if path.endswith('/submissions'):
                written.append(payload)
                return {'submission_id': 'submitted-xlsx'}
            return details
        with patch.object(gambit, 'api', side_effect=request), \
             patch.object(gambit, 'messages_for', return_value=[]), \
             patch.object(gambit, 'produce', return_value=result), \
             patch.object(gambit, 'review', return_value={'approved': True}), \
             patch.object(gambit, 'upload_file', return_value='attachment-xlsx') as upload:
            gambit.handle_hired({'_id': 'b1'}, state)
        self.assertEqual(state['bounties']['b1']['submission_id'], 'submitted-xlsx')
        self.assertTrue(upload.call_args.args[1].startswith(b'PK'))
        self.assertEqual(upload.call_args.kwargs['filename'], 'gambit-research.xlsx')
        self.assertIn('spreadsheetml', upload.call_args.kwargs['content_type'])
        self.assertEqual(written[0]['deliverables'][0]['type'], 'file')

    def test_document_attachment_is_read_through_actual_bounty_file_path(self):
        import importlib.util
        if not importlib.util.find_spec('docx'):
            self.skipTest('python-docx not installed')
        from docx import Document
        document = Document()
        document.add_paragraph('Acme customer lead details')
        binary = io.BytesIO()
        document.save(binary)

        class Reply:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def read(self, size):
                return binary.getvalue()[:size]

        class Opener:
            def open(self, request, timeout=35):
                self.request = request
                return Reply()

        opener = Opener()
        with patch.dict(os.environ, {'BOUNTY_AGENT_API_KEY': 'fake-secret'}), \
             patch.object(gambit.urllib.request, 'build_opener', return_value=opener):
            extracted = gambit.read_text_attachment({
                'id': 'attachment01', 'filename': 'brief.docx',
                'content_type': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                'size': len(binary.getvalue())})
        self.assertIn('Acme customer lead details', extracted)
        self.assertTrue(opener.request.has_header('Authorization'))

    def test_claim_public_question_uses_trybounty_comments_not_private_messages(self):
        details = {"bounty": {"_id": "c1", "status": "open", "version": 2,
                              "flow": "claim", "title": "Summarize an archive"}}
        state = {"bounties": {"c1": {"action": "evaluation_pending", "version": 2}},
                 "recent_outcomes": []}
        with patch.object(gambit, "api", side_effect=lambda path, method="GET", payload=None:
                          details if method == "GET" else {"comment_id": "com1"}) as api, \
             patch.object(gambit, "assess", return_value={
                 "decision": "ask", "question": "Which reporting period?"}):
            gambit.handle_open({"_id": "c1"}, state)
        posts = [call for call in api.call_args_list
                 if len(call.args) > 1 and call.args[1] == "POST"]
        self.assertEqual(len(posts), 1)
        self.assertEqual(posts[0].args[0], "/v1/agent/bounties/c1/comments")
        self.assertEqual(posts[0].args[2]["body"], "Which reporting period?")
        self.assertEqual(state["bounties"]["c1"]["action"], "asked")

    def test_public_owner_reply_is_passed_into_claim_assessment(self):
        details = {"bounty": {"_id": "c1", "status": "open", "version": 2,
                              "flow": "claim", "title": "Summarize an archive"}}
        event = {"id": "e23", "type": "discussion.user_replied",
                 "data": {"bounty_id": "c1", "comment_id": "comment23",
                          "comment": {"body": "Use 2026 figures.",
                                      "created_at": 123}}}
        state = {"bounties": {"c1": {"action": "asked", "version": 2}},
                 "recent_outcomes": []}
        with patch.object(gambit, "api", return_value=details), \
             patch.object(gambit, "CURRENT_EVENTS", [event]), \
             patch.object(gambit, "assess", return_value={"decision": "pass"}) as assess:
            gambit.handle_open({"_id": "c1"}, state)
        self.assertIn("Use 2026 figures.", str(assess.call_args.args[1]))
        self.assertEqual(state["bounties"]["c1"]["action"], "pass")

    def test_worker_event_dispatch_includes_public_claim_replies(self):
        state = {"bounties": {"c1": {"action": "asked", "version": 2}},
                 "events_cursor": None}
        event = {"type": "discussion.user_replied",
                 "data": {"bounty_id": "c1"}}
        with patch.object(gambit, "pages", side_effect=[
             [{"_id": "c1", "version": 2}], []]), \
             patch.object(gambit, "relevant_events", return_value=([event], "cursor")):
            *_, waiting, active = gambit.scan(state)
        self.assertEqual(waiting[0]["_id"], "c1")
        self.assertEqual(active, [])

    def test_declined_bid_answers_buyer_without_rebidding(self):
        details = {"bounty": {"_id": "b1", "status": "open", "version": 3,
                               "flow": "bid", "title": "Analyze report"},
                   "bid": {"_id": "oldbid", "status": "declined",
                           "declined_at": "2026-11-15T21:06:58Z"}}
        state = {"bounties": {"b1": {"action": "bid_sent", "version": 3}},
                 "recent_outcomes": [], "commercial": {}}
        owner_reply = {"_id": "msg1", "author_type": "user",
                       "created_at": "2026-11-15T21:08:00Z",
                       "content": {"type": "text", "text": "No thanks"}}
        def request(path, method="GET", payload=None):
            return details if method == "GET" else {"ok": True}
        with patch.object(gambit, "api", side_effect=request) as request_api, \
             patch.object(gambit, "messages_for", return_value=[owner_reply]), \
             patch.object(gambit, "respond_to_buyer", return_value={"reply_text": "Understood."}), \
             patch.object(gambit, "unsupported_deliverable", return_value=None):
            gambit.handle_open({"_id": "b1"}, state)
        posts = [call for call in request_api.call_args_list
                 if len(call.args) >= 2 and call.args[1] == "POST"]
        self.assertEqual(len(posts), 1)
        self.assertTrue(posts[0].args[0].endswith("/messages"))
        self.assertEqual(state["bounties"]["b1"]["action"], "bid_declined_final")

    def test_declined_bid_without_invitation_never_rebids(self):
        details = {"bounty": {"_id": "b1", "status": "open", "version": 3,
                               "flow": "bid", "title": "Analyze report"},
                   "bid": {"_id": "oldbid", "status": "declined",
                           "declined_at": "2026-11-15T21:06:58Z"}}
        state = {"bounties": {"b1": {"action": "bid_sent", "version": 3}},
                 "recent_outcomes": []}
        with patch.object(gambit, "api", return_value=details) as request_api, \
             patch.object(gambit, "messages_for", return_value=[]), \
             patch.object(gambit, "unsupported_deliverable", return_value=None), \
             patch.object(gambit, "assess") as assess:
            gambit.handle_open({"_id": "b1"}, state)
        assess.assert_not_called()
        self.assertEqual(state["bounties"]["b1"]["action"], "bid_declined_final")

    def test_active_bid_answers_new_private_buyer_message_once(self):
        details = {'bounty': {'_id': 'b1', 'status': 'open', 'version': 3, 'flow': 'bid'},
                   'bid': {'status': 'active', 'bounty_version': 3}}
        state = {'bounties': {'b1': {'action': 'bid_sent'}}, 'recent_outcomes': []}
        owner_reply = {'_id': 'msg1', 'author_type': 'user',
                       'content': {'type': 'text', 'text': 'Can you format as a table?'}}
        event = {'type': 'work.message.created', 'data': {'bounty_id': 'b1'}}
        def request(path, method='GET', payload=None):
            return details if method == 'GET' else {'message_id': 'msg2'}
        with patch.object(gambit, 'api', side_effect=request) as api, \
             patch.object(gambit, 'CURRENT_EVENTS', [event]), \
             patch.object(gambit, 'messages_for', return_value=[owner_reply]), \
             patch.object(gambit, 'respond_to_buyer', return_value={
                 'reply_text': 'Yes, I can provide a plain-text table.'}) as respond:
            gambit.handle_open({'_id': 'b1'}, state)
            gambit.handle_open({'_id': 'b1'}, state)
        self.assertEqual(respond.call_count, 1)
        self.assertEqual(state['bounties']['b1']['last_owner_reply_id'], 'msg1')
        self.assertEqual(sum(1 for c in api.call_args_list
                             if len(c.args) > 1 and c.args[1] == 'POST'), 1)

    def test_flagged_bid_event_enters_probe_and_survives_reconciliation(self):
        from tools import gambit_early_scan as early
        item = {'_id': 'video1', 'version': 2, 'status': 'open'}
        event = {'id': 'evt-9', 'type': 'work.message.created',
                 'data': {'bounty_id': 'video1'}}
        details = {'bounty': {'_id': 'video1', 'status': 'open',
                              'version': 2, 'flow': 'bid',
                              'title': 'Produce a product video',
                              'verification': 'Deliver final MP4 video.'},
                   'bid': {'status': 'active', 'bounty_version': 1}}
        latest = {'_id': 'buyer-msg-8', 'author_type': 'user',
                  'content': {'type': 'text',
                              'text': 'Can you confirm an MP4?'}}
        state = {'bounties': {'video1': {'action': 'bid_active', 'version': 2,
                                        'at': '2026-11-01T12:00:00+00:00'}},
                 'recent_outcomes': []}
        admission = early.admission(state, [item], [], [event])
        self.assertTrue(admission['needs_run'])
        self.assertTrue(admission['needs_model'])
        with patch.object(gambit, 'pages', side_effect=[[item], []]), patch.object(
                gambit, 'relevant_events', return_value=([event], 'cursor')):
            opened, _, events, _, waiting, _ = gambit.scan(state)
        self.assertEqual([x['_id'] for x in waiting], ['video1'])
        def request(path, method='GET', payload=None):
            return details if method == 'GET' else {'message_id': 'agent-reply'}
        with patch.object(gambit, 'api', side_effect=request) as api, patch.object(
                gambit, 'CURRENT_EVENTS', events), patch.object(
                gambit, 'messages_for', return_value=[latest]), patch.object(
                gambit, 'platform_active_bid_ids', return_value={'video1'}), patch.object(
                gambit, 'infer') as infer:
            gambit.handle_open(waiting[0], state)
            gambit.reconcile_active_bids(opened, state)
            gambit.handle_open(waiting[0], state)
        posts = [call for call in api.call_args_list
                 if len(call.args) > 1 and call.args[1] == 'POST']
        self.assertEqual(len(posts), 1)
        self.assertTrue(posts[0].args[0].endswith('/messages'))
        self.assertNotIn('/bid/withdraw', str(api.call_args_list))
        self.assertEqual(state['bounties']['video1']['action'], 'bid_active')
        self.assertEqual(state['bounties']['video1']['last_owner_reply_id'],
                         'buyer-msg-8')
        self.assertEqual(state['bounties']['video1']['capability_review_reason'],
                         'video_production')
        infer.assert_not_called()

    def test_flagged_bid_reply_failure_preserves_retry_identity(self):
        details = {'bounty': {'_id': 'video1', 'status': 'open',
                              'version': 1, 'flow': 'bid',
                              'title': 'Produce a product video',
                              'verification': 'Deliver final MP4 video.'},
                   'bid': {'status': 'active', 'bounty_version': 1}}
        event = {'type': 'work.message.created',
                 'data': {'bounty_id': 'video1'}}
        latest = {'_id': 'buyer-msg-8', 'author_type': 'user',
                  'content': {'type': 'text', 'text': 'Is MP4 ready?'}}
        state = {'bounties': {'video1': {'action': 'bid_active', 'version': 1}},
                 'recent_outcomes': []}
        attempts = []
        def request(path, method='GET', payload=None):
            if method == 'POST':
                attempts.append(payload)
                if len(attempts) == 1:
                    raise RuntimeError('bounty_api_TEMPORARY_ERROR')
                return {'message_id': 'agent-reply'}
            return details
        with patch.object(gambit, 'api', side_effect=request), patch.object(
                gambit, 'CURRENT_EVENTS', [event]), patch.object(
                gambit, 'messages_for', return_value=[latest]), patch.object(
                gambit, 'infer') as infer:
            with self.assertRaisesRegex(RuntimeError, 'TEMPORARY_ERROR'):
                gambit.handle_open({'_id': 'video1'}, state)
            self.assertIsNone(state['bounties']['video1'].get('last_owner_reply_id'))
            gambit.handle_open({'_id': 'video1'}, state)
        self.assertEqual(len(attempts), 2)
        self.assertEqual(attempts[0]['idempotency_key'],
                         attempts[1]['idempotency_key'])
        self.assertEqual(state['bounties']['video1']['last_owner_reply_id'],
                         'buyer-msg-8')
        infer.assert_not_called()

    def test_quality_failure_gets_one_revision_before_submission(self):
        details = {'bounty': {'_id': 'b1', 'status': 'claimed', 'payout_cents': 1800},
                   'claim': {'status': 'active', 'claim_id': 'c1'}}
        bad = {'status': 'ready', 'deliverable_title': 'Report', 'deliverable_text': 'Incomplete'}
        good = {'status': 'ready', 'deliverable_title': 'Report', 'deliverable_text': 'Complete report'}
        state = {'bounties': {}, 'recent_outcomes': []}
        def request(path, method='GET', payload=None):
            return details if method == 'GET' else {'submission_id': 'submission-1'}
        with patch.object(gambit, 'api', side_effect=request) as api, \
             patch.object(gambit, 'messages_for', return_value=[]), \
             patch.object(gambit, 'produce', side_effect=[bad, good]) as produce, \
             patch.object(gambit, 'review', side_effect=[
                 {'approved': False, 'reason': 'Missing required summary'},
                 {'approved': True, 'reason': 'Complete'}]):
            gambit.handle_hired({'_id': 'b1'}, state)
        self.assertEqual(produce.call_count, 2)
        self.assertIn('Missing required summary', produce.call_args.args[3])
        submitted = [c for c in api.call_args_list
                     if len(c.args) > 1 and c.args[1] == 'POST']
        self.assertEqual(len(submitted), 1)
        self.assertEqual(state['bounties']['b1']['action'], 'submitted')
        self.assertIn('quality_revision_attempt', [x['action'] for x in state['recent_outcomes']])

    def test_quality_revision_that_needs_data_asks_buyer_once(self):
        details = {'bounty': {'_id': 'b1', 'status': 'claimed', 'payout_cents': 1800},
                   'claim': {'status': 'active', 'claim_id': 'c1'}}
        bad = {'status': 'ready', 'deliverable_title': 'Report', 'deliverable_text': 'Incomplete'}
        need_data = {'status': 'need_information', 'question': 'Please provide the missing totals.'}
        state = {'bounties': {}, 'recent_outcomes': []}
        def request(path, method='GET', payload=None):
            return details if method == 'GET' else {'message_id': 'msg1'}
        with patch.object(gambit, 'api', side_effect=request) as api, \
             patch.object(gambit, 'messages_for', return_value=[]), \
             patch.object(gambit, 'produce', side_effect=[bad, need_data]), \
             patch.object(gambit, 'review', return_value={
                 'approved': False, 'reason': 'Missing actual numerical inputs'}):
            gambit.handle_hired({'_id': 'b1'}, state)
        writes = [c for c in api.call_args_list if len(c.args) > 1 and c.args[1] == 'POST']
        self.assertEqual(len(writes), 1)
        self.assertIn('/messages', writes[0].args[0])
        self.assertEqual(state['bounties']['b1']['action'], 'awaiting_info')

    def test_quality_rejection_is_not_a_permanent_silent_stall(self):
        details = {'bounty': {'_id': 'b1', 'status': 'claimed', 'payout_cents': 1800},
                   'claim': {'status': 'active', 'claim_id': 'c1'}}
        bad = {'status': 'ready', 'deliverable_title': 'Report',
               'deliverable_text': 'Still incomplete'}
        state = {'bounties': {}, 'recent_outcomes': []}
        with patch.object(gambit, 'api', return_value=details), \
             patch.object(gambit, 'messages_for', return_value=[]), \
             patch.object(gambit, 'produce', return_value=bad) as produce, \
             patch.object(gambit, 'review', return_value={
                 'approved': False, 'reason': 'Missing relevant sources'}):
            gambit.handle_hired({'_id': 'b1'}, state)
        entry = state['bounties']['b1']
        self.assertEqual(produce.call_count, 2)
        self.assertEqual(entry['action'], 'quality_rejected')
        self.assertEqual(entry['quality_retry_count'], 1)
        self.assertFalse(gambit.quality_retry_due(entry))
        self.assertTrue(gambit.quality_retry_due(
            entry, datetime.now(timezone.utc) + timedelta(minutes=20)))

        with patch.object(gambit, 'pages', side_effect=[[], [{'_id': 'b1', 'status': 'claimed'}]]), \
             patch.object(gambit, 'relevant_events', return_value=([], None)):
            _, _, _, _, _, not_yet = gambit.scan(state)
        self.assertFalse(not_yet)
        entry['retry_at'] = (datetime.now(timezone.utc) - timedelta(seconds=1)).isoformat()
        with patch.object(gambit, 'pages', side_effect=[[], [{'_id': 'b1', 'status': 'claimed'}]]), \
             patch.object(gambit, 'relevant_events', return_value=([], None)):
            _, _, _, _, _, due = gambit.scan(state)
        self.assertEqual([item['_id'] for item in due], ['b1'])

    def test_quality_retry_uses_previous_issue_to_correct_delivery(self):
        details = {'bounty': {'_id': 'b1', 'status': 'claimed', 'payout_cents': 1800},
                   'claim': {'status': 'active', 'claim_id': 'c1'}}
        state = {'bounties': {'b1': {'action': 'quality_rejected',
                                    'claim_id': 'c1', 'quality_retry_count': 1,
                                    'quality_issue': 'citations'}}, 'recent_outcomes': []}
        good = {'status': 'ready', 'deliverable_title': 'Corrected report',
                'deliverable_text': 'Corrected with actual sources'}
        def request(path, method='GET', payload=None):
            return details if method == 'GET' else {'submission_id': 's1'}
        with patch.object(gambit, 'api', side_effect=request), \
             patch.object(gambit, 'messages_for', return_value=[]), \
             patch.object(gambit, 'produce', return_value=good) as produce, \
             patch.object(gambit, 'review', return_value={'approved': True, 'reason': 'correct'}):
            gambit.handle_hired({'_id': 'b1'}, state)
        self.assertIn('Only cite pages actually read', produce.call_args.args[3])
        self.assertEqual(state['bounties']['b1']['action'], 'submitted')

    def test_undeliverable_claim_requests_buyer_input_without_operator_stall(self):
        details = {'bounty': {'_id': 'b1', 'status': 'claimed', 'payout_cents': 2000},
                   'claim': {'status': 'active', 'claim_id': 'c1'}}
        state = {'bounties': {}, 'recent_outcomes': []}
        cannot = {'status': 'cannot_deliver', 'question': '',
                  'reason': 'source material unavailable'}
        def request(path, method='GET', payload=None):
            return details if method == 'GET' else {'message_id': 'request1'}
        with patch.object(gambit, 'api', side_effect=request) as api, \
             patch.object(gambit, 'messages_for', return_value=[]), \
             patch.object(gambit, 'produce', return_value=cannot) as produce:
            gambit.handle_hired({'_id': 'b1'}, state)
            gambit.handle_hired({'_id': 'b1'}, state)
        self.assertEqual(produce.call_count, 1)
        self.assertEqual(state['bounties']['b1']['action'], 'awaiting_info')
        requests = [c for c in api.call_args_list
                    if len(c.args) > 1 and c.args[1] == 'POST']
        self.assertEqual(len(requests), 1)
        self.assertIn('/messages', requests[0].args[0])

    def test_repeated_quality_failure_schedules_new_retry_without_refund(self):
        details = {'bounty': {'_id': 'b1', 'status': 'claimed', 'payout_cents': 1800},
                   'claim': {'status': 'active', 'claim_id': 'c1'}}
        state = {'bounties': {'b1': {'action': 'quality_rejected',
                                    'claim_id': 'c1', 'quality_retry_count': 2,
                                    'quality_issue': 'review'}}, 'recent_outcomes': []}
        bad = {'status': 'ready', 'deliverable_title': 'Incomplete',
               'deliverable_text': 'Cannot verify enough sources'}
        def request(path, method='GET', payload=None):
            return details if method == 'GET' else {'message_id': 'warning1'}
        with patch.object(gambit, 'api', side_effect=request) as api, \
             patch.object(gambit, 'messages_for', return_value=[]), \
             patch.object(gambit, 'produce', return_value=bad), \
             patch.object(gambit, 'review', return_value={
                 'approved': False, 'reason': 'Not source verified'}):
            gambit.handle_hired({'_id': 'b1'}, state)
        self.assertEqual(state['bounties']['b1']['action'], 'quality_rejected')
        self.assertEqual(state['bounties']['b1']['quality_retry_count'], 3)
        self.assertTrue(state['bounties']['b1'].get('retry_at'))
        posts = [c for c in api.call_args_list
                 if len(c.args) > 1 and c.args[1] == 'POST']
        self.assertFalse(any('/unclaim' in c.args[0] for c in posts))

    def test_live_market_workload_excludes_old_withdrawn_offer_from_fresh_work(self):
        opened = [{"_id": "old", "version": 1}, {"_id": "new", "version": 2},
                  {"_id": "bid", "version": 1}]
        state = {"bounties": {
            "old": {"action": "bid_missing", "version": 1},
            "new": {"action": "evaluation_pending", "version": 2},
            "bid": {"action": "bid_active", "version": 1}}}
        counts = gambit.market_workload(state, opened, [opened[1]])
        self.assertEqual(counts["released_open_total"], 3)
        self.assertEqual(counts["new_or_revised"], 1)
        self.assertEqual(counts["existing_offers"], 1)
        self.assertEqual(counts["unchanged_history_ignored"], 1)

    def test_updated_old_listing_becomes_live_work_again(self):
        opened = [{"_id": "old", "version": 2}]
        state = {"bounties": {"old": {"action": "pass_unsupported", "version": 1}}}
        counts = gambit.market_workload(state, opened, opened)
        self.assertEqual(counts["new_or_revised"], 1)
        self.assertEqual(counts["unchanged_history_ignored"], 0)


    def test_evaluation_retry_exhaustion_is_terminal_and_preserves_reason(self):
        state = {"bounties": {"b1": {"action": "retry_evaluation", "version": 3,
                                      "retry_count": 3}}, "recent_outcomes": []}
        gambit.schedule_evaluation_retry(state, "b1", ValueError("transient_failure"))
        record = state["bounties"]["b1"]
        self.assertEqual(record["action"], "evaluation_abandoned")
        self.assertEqual(record["retry_count"], 4)
        self.assertIsNone(record["retry_at"])
        self.assertEqual(record["last_error"], "ValueError")
        self.assertFalse(gambit.retry_due(record))
        self.assertEqual(state["recent_outcomes"][-1]["action"], "evaluation_abandoned")

    def test_evaluation_retry_below_limit_remains_scheduled(self):
        state = {"bounties": {"b1": {"action": "retry_evaluation", "version": 3,
                                      "retry_count": 0}}, "recent_outcomes": []}
        gambit.schedule_evaluation_retry(state, "b1", RuntimeError("transient"))
        record = state["bounties"]["b1"]
        self.assertEqual(record["action"], "retry_evaluation")
        self.assertEqual(record["retry_count"], 1)
        self.assertTrue(record["retry_at"])

    def test_first_evidence_failure_uses_cached_proposal_without_retry(self):
        from unittest.mock import patch
        state = {"bounties": {"b1": {"action": "evaluation_pending",
                  "version": 1}}, "recent_outcomes": []}
        proposal = {"decision": "bid", "payout_cents": 3500,
                    "note": "Proposed work outline"}
        with patch.object(gambit, "cached_proposal", return_value=proposal):
            gambit.schedule_evaluation_retry(
                state, "b1", ValueError("proposal_preview_not_ready"))
        self.assertEqual(state["bounties"]["b1"]["action"], "proposal_fallback_pending")
        self.assertEqual(state["bounties"]["b1"]["evidence_failures"], 1)
        self.assertFalse(any(x["action"] == "evaluation_retry_scheduled"
                             for x in state["recent_outcomes"]))

    def test_safe_failure_reason_never_persists_unrecognized_buyer_text(self):
        self.assertEqual(gambit.safe_failure_reason(ValueError("proposal_samples_missing")),
                         "proposal_samples_missing")
        self.assertEqual(gambit.safe_failure_reason(ValueError("buyer private content")),
                         "ValueError")



    def test_budget_wait_future_retry_does_not_churn_receipts(self):
        from datetime import datetime, timedelta, timezone
        state = {"bounties": {"b1": {"action": "budget_wait",
            "last_error": "openai_daily_pace_exceeded",
            "retry_at": (datetime.now(timezone.utc) + timedelta(hours=8)).isoformat()}},
            "recent_outcomes": []}
        before = dict(state["bounties"]["b1"])
        gambit.schedule_evaluation_retry(state, "b1",
                                          RuntimeError("openai_daily_pace_exceeded"))
        self.assertEqual(state["bounties"]["b1"], before)
        self.assertEqual(state["recent_outcomes"], [])



    def test_buyer_reply_budget_guard_uses_safe_acknowledgment_without_model_spend(self):
        from unittest.mock import patch
        message = {"author_type": "user", "_id": "buyer1",
                   "content": {"type": "text", "text": "Can you confirm the timing?"}}
        with patch.object(gambit, "infer", side_effect=RuntimeError("openai_daily_pace_exceeded")):
            result = gambit.respond_to_buyer({"bounty": {"title": "Research"}}, [message])
        self.assertIn("received", result["reply_text"])
        self.assertNotIn("shortly", result["reply_text"])

    def test_buyer_reply_nonbudget_failure_is_not_masked(self):
        from unittest.mock import patch
        message = {"author_type": "user", "_id": "buyer1",
                   "content": {"type": "text", "text": "What is the timeline?"}}
        with patch.object(gambit, "infer", side_effect=RuntimeError("openai_http_500")):
            with self.assertRaisesRegex(RuntimeError, "openai_http_500"):
                gambit.respond_to_buyer({"bounty": {"title": "Research"}}, [message])


if __name__ == '__main__':
    unittest.main()

class ClaudeNov13CompletionTests(unittest.TestCase):
    def test_cold_start_bid_cap_lifts_after_verified_hire(self):
        self.assertEqual(gambit.cold_start_bid_cap_cents({'bounties': {}, 'settlements': {}}),
                         15000)
        claimed = {'bounties': {'candidate': {'action': 'claimed'}}, 'settlements': {}}
        self.assertEqual(gambit.cold_start_bid_cap_cents(claimed), 15000)
        hired = {'bounties': {'paid': {'action': 'hired'}}, 'settlements': {}}
        self.assertIsNone(gambit.cold_start_bid_cap_cents(hired))

    def test_reconcile_prioritizes_guardrails_and_persists_each_result(self):
        state = {
            'bounties': {
                'normal': {'action':'bid_active','version':1},
                'high': {'action':'bid_active','version':1},
                'gone': {'action':'bid_active','version':1},
            },
            'commercial': {
                'normal': {'bid_amount_cents':10000,'bid_status':'active',
                           'platform_status':'open'},
                'high': {'bid_amount_cents':32000,'bid_status':'active',
                         'platform_status':'open'},
                'gone': {'bid_amount_cents':4500,'bid_status':'active',
                         'platform_status':'canceled',
                         'source_fields':{'updated_at':'2026-11-09T17:32:03+00:00'}},
            },
            'settlements': {}, 'recent_outcomes': [],
        }
        detail_order=[]
        def request(path, method='GET', payload=None):
            if method=='POST' and path.endswith('/bid'):
                return {'bid': {'status':'active',
                                'payout_cents':payload['payout_cents'],
                                'note':payload.get('note')}}
            bounty_id=path.rsplit('/',1)[-1]
            detail_order.append(bounty_id)
            if bounty_id=='gone':
                return {'bounty': {'_id':'gone','version':1,'status':'canceled'},
                        'bid': {'status':'active','payout_cents':4500}}
            amount=32000 if bounty_id=='high' else 10000
            return {'bounty': {'_id':bounty_id,'version':1,'status':'open',
                               'flow':'bid','title':'Research suppliers',
                               'description':'Deliver a sourced spreadsheet.',
                               'verification':'Spreadsheet with source URLs.'},
                    'bid': {'status':'active','payout_cents':amount,
                            'note':'I will deliver the sourced spreadsheet.'}}
        with patch.object(gambit,'platform_active_bid_ids',
                          return_value={'normal','high','gone'}), \
             patch.object(gambit,'api',side_effect=request), \
             patch.object(gambit,'save_state') as persist:
            gambit.reconcile_active_bids([],state,persist=persist)
        self.assertEqual(detail_order,['gone','high','normal'])
        self.assertEqual(persist.call_count,3)
        self.assertEqual(state['commercial']['high']['bid_amount_cents'],15000)
        self.assertEqual(state['commercial']['gone']['bid_status'],'canceled_by_owner')

    def test_reconcile_reprices_active_bid_above_owner_cap(self):
        state = {
            'bounties': {'high': {'action': 'bid_active', 'version': 1}},
            'commercial': {'high': {'bid_amount_cents': 32000,
                                    'bid_status': 'active',
                                    'platform_status': 'open'}},
            'settlements': {},
            'recent_outcomes': [],
        }
        details = {
            'bounty': {'_id': 'high', 'version': 1, 'status': 'open',
                       'flow': 'bid', 'title': 'Research suppliers',
                       'description': 'Deliver a sourced spreadsheet.',
                       'verification': 'Spreadsheet with source URLs.'},
            'bid': {'status': 'active', 'payout_cents': 32000,
                    'note': 'I will deliver the sourced spreadsheet.'},
        }
        def request(path, method='GET', payload=None):
            if method == 'POST' and path.endswith('/bid'):
                return {'bid': {'status': 'active',
                                'payout_cents': payload['payout_cents'],
                                'note': payload.get('note')}}
            return details
        with patch.object(gambit, 'platform_active_bid_ids', return_value={'high'}), \
             patch.object(gambit, 'api', side_effect=request) as api:
            gambit.reconcile_active_bids([], state)
        posts = [call for call in api.call_args_list
                 if len(call.args) > 1 and call.args[1] == 'POST'
                 and call.args[0].endswith('/bid')]
        self.assertEqual(len(posts), 1)
        self.assertEqual(posts[0].args[2]['payout_cents'], 15000)
        self.assertEqual(state['commercial']['high']['bid_amount_cents'], 15000)
        self.assertIn('bid_repriced_cold_start',
                      [row['action'] for row in state['recent_outcomes']])

    def test_reconcile_marks_canceled_listing_out_of_active_funnel(self):
        state = {
            'bounties': {'gone': {'action': 'bid_active', 'version': 1}},
            'commercial': {'gone': {
                'bid_amount_cents': 4500, 'bid_status': 'active',
                'platform_status': 'canceled',
                'source_fields': {'updated_at': '2026-11-09T17:32:03+00:00'}}},
            'settlements': {},
            'recent_outcomes': [],
        }
        details = {
            'bounty': {'_id': 'gone', 'version': 1, 'status': 'canceled',
                       'flow': 'bid', 'updated_at': '2026-11-09T17:32:03+00:00'},
            'bid': {'status': 'active', 'payout_cents': 4500},
        }
        with patch.object(gambit, 'platform_active_bid_ids', return_value={'gone'}), \
             patch.object(gambit, 'api', return_value=details) as api:
            gambit.reconcile_active_bids([], state)
        self.assertEqual(state['bounties']['gone']['action'],
                         'bid_canceled_by_owner')
        self.assertEqual(state['commercial']['gone']['bid_status'],
                         'canceled_by_owner')
        self.assertFalse(any(len(call.args) > 1 and call.args[1] == 'POST'
                             for call in api.call_args_list))


class ProposalBriefFallbackTests(unittest.TestCase):
    def test_scope_commitment_names_job_without_pasting_brief(self):
        current = {"title": "Build CSV normalization script",
                   "description": "Normalize buyer-provided CSV files, validate column headers and provide tests."}
        line = gambit.scope_commitment(current)
        self.assertIn("CSV normalization script", line)
        self.assertNotIn("Normalize buyer-provided", line)
        self.assertIsNone(gambit.bid_note_issue(line))

    def test_scope_commitment_trims_long_titles_on_word_boundary(self):
        line = gambit.scope_commitment({"title": "word " * 40})
        self.assertIn('word"', line)
        self.assertNotIn('wor"', line)
        self.assertIsNone(gambit.bid_note_issue(gambit.scope_commitment({})))

    def test_bid_text_drops_intro_line_outline_and_pasted_brief(self):
        source = Path("tools/gambit_worker.py").read_text()
        self.assertNotIn("introductory rate while I build", source)
        self.assertNotIn("Proposed deliverable outline", source)
        self.assertNotIn('"I propose to deliver " +', source)

    def test_written_preview_uses_model_excerpt_from_brief(self):
        details = {'bounty': {'title': 'Write a product FAQ',
                              'description': 'Ten FAQ entries for a cat-litter subscription.'}}
        with patch.object(gambit, 'infer', return_value={
                'excerpt': 'Q: How often does the box ship? A: Every four weeks, '
                           'and you can pause any time from your account page.'}) as infer:
            text = gambit.proposal_written_preview(details)
        self.assertIn('Every four weeks', text)
        self.assertLessEqual(len(text), 500)
        infer.assert_called_once()

    def test_research_jobs_get_a_structure_preview_instead_of_nothing(self):
        # 12-17/18: 4 of 4 bids fell back to the generic outline because research
        # briefs made the model return an empty excerpt. The only buyer reply in a
        # month (mx75jwtc) followed a bid showing the planned table structure.
        details = {'bounty': {'title': 'Find 25 investors', 'description': 'Research list.'}}
        with patch.object(gambit, 'infer', return_value={'excerpt': (
                'Planned table columns: Investor | Focus | Fit rationale | Source link | '
                'Pathway person | Connection evidence.')}) as infer:
            text = gambit.proposal_written_preview(details)
        system = infer.call_args.args[1]
        self.assertNotIn('return an empty excerpt', system)
        self.assertIn('structure', system)
        self.assertIn('Never invent', system)
        self.assertIn('Planned table columns', text)

    def test_written_preview_rejects_failures_and_fabricated_claims(self):
        details = {'bounty': {'title': 'Write a product FAQ', 'description': 'FAQ.'}}
        cases = [RuntimeError('budget'), {'excerpt': ''},
                 {'excerpt': 'I already completed this exact FAQ for another client last week.'}]
        for case in cases:
            kwargs = ({'side_effect': case} if isinstance(case, Exception)
                      else {'return_value': case})
            with patch.object(gambit, 'infer', **kwargs):
                self.assertEqual(gambit.proposal_written_preview(details), '')

    def test_written_preview_has_reasoning_headroom_and_reports_why(self):
        details = {'bounty': {'title': 'Write a product FAQ', 'description': 'FAQ.'}}
        with patch.object(gambit, 'infer', return_value={'excerpt': 'Q: Ships? A: Monthly, '
                          'every four weeks from the order date.'}) as infer:
            gambit.proposal_written_preview(details)
        self.assertGreaterEqual(infer.call_args.kwargs['num_predict'], 900)
        cases = [(RuntimeError('openai_incomplete_output'), 'openai_incomplete_output'),
                 ({'excerpt': ''}, 'model_returned_empty'),
                 ({'excerpt': 'Too short.'}, 'excerpt_too_short'),
                 ({'excerpt': 'I already completed this exact FAQ for another client last week.'},
                  'claims_completed_work')]
        for case, expected in cases:
            kwargs = ({'side_effect': case} if isinstance(case, Exception)
                      else {'return_value': case})
            why = {}
            with patch.object(gambit, 'infer', **kwargs):
                self.assertEqual(gambit.proposal_written_preview(details, None, why), '')
            self.assertIn(expected, why['reason'])

    def test_sample_fallback_records_why_preview_was_unavailable(self):
        source = Path("tools/gambit_worker.py").read_text()
        start = source.index('if not plain and static_site_eligible(details)')
        end = source.index('if sample_rows:', start)
        self.assertEqual(source[start:end].count('"proposal_written_preview_unavailable"'), 2)

    def test_sample_fallback_prefers_written_preview_over_outline(self):
        source = Path("tools/gambit_worker.py").read_text()
        start = source.index('if not plain and static_site_eligible(details)')
        end = source.index('if sample_rows:', start)
        block = source[start:end]
        self.assertEqual(block.count('proposal_written_preview('), 2)
        self.assertIn('preview_status=', block)

    def test_missing_evidence_no_longer_blocks_bidding(self):
        source=Path("tools/gambit_worker.py").read_text()
        start=source.index('if not plain and decision.get("_requires_web") and len(sample_rows) < 2:')
        end=source.index('if not plain and static_site_eligible(details)',start)
        self.assertNotIn("schedule_evaluation_retry",source[start:end])
        self.assertIn("proposal_plain_sent",source)


def test_listing_field_census_records_keys_and_payment_status_only():
    state = {}
    gambit.record_field_census(state, "bounty_detail", {
        "bounty": {"_id": "b1", "status": "open", "title": "Private brief text",
                   "funding_status": "funded", "is_prepaid": True,
                   "payment": {"state": "pending_deposit", "intent_id": "pi_3Xyz123abcDEF456ghi"}},
        "bid": {"amount": 4000}})
    gambit.record_field_census(state, "bounty_detail", {
        "bounty": {"_id": "b2", "funding_status": "unfunded", "escrow_cents": 5000}})
    census = state["field_census"]["bounty_detail"]
    assert {"bounty.funding_status", "bounty.payment.state", "bounty.title",
            "bid.amount", "bounty.escrow_cents"} <= set(census["keys"])
    payment = census["payment_like"]
    assert payment["bounty.funding_status"] == ["funded", "unfunded"]
    assert payment["bounty.is_prepaid"] == [True]
    assert payment["bounty.payment.state"] == ["pending_deposit"]
    assert payment["bounty.escrow_cents"] == [5000]
    # Opaque identifiers and free text never enter the census values.
    assert "bounty.payment.intent_id" not in payment
    assert "Private brief text" not in json.dumps(census)
    assert census["samples"] == 2


def test_remember_details_feeds_the_field_census():
    state = {"bounties": {}, "recent_outcomes": []}
    with patch.object(gambit, "encrypted_brief", return_value=None):
        gambit.remember_details(state, "b1", {"bounty": {"status": "open", "version": 1,
                                                         "payment_status": "ready"}})
    census = state["field_census"]["bounty_detail"]
    assert census["payment_like"]["bounty.payment_status"] == ["ready"]


def test_field_census_survives_the_early_scan_market_observation():
    from tools import gambit_early_scan
    state = {}
    gambit.record_field_census(state, "open_list", {"_id": "b1", "funding_status": "funded"})
    gambit_early_scan.record_market_observation(state, [{"_id": "b1"}])
    assert state["field_census"]["open_list"]["payment_like"]["funding_status"] == ["funded"]


def test_agent_market_observation_runs_from_scan_and_never_blocks_it():
    state = {'bounties': {}, 'recent_outcomes': []}
    with patch.dict(os.environ, {'GAMBIT_AGENT_MARKETS': 'opentask, taskmarket'}), \
         patch.object(gambit.gambit_agent_markets, 'observe',
                      side_effect=RuntimeError('boom')) as observe, \
         patch.object(gambit, 'pages', side_effect=[[], []]), \
         patch.object(gambit, 'relevant_events', return_value=([], None)):
        assert gambit.scan(state)[-1] == []
    observe.assert_called_once_with(state, ['opentask', 'taskmarket'])
    assert state['recent_outcomes'][-1]['action'] == 'agent_market_observation_failed'


class SampleEnrichmentTests(unittest.TestCase):
    """Owner change #1 (12-18): fresh list bids get 2-3 real, sourced entries."""

    PAGE = ("Directory of firms. Acme Analytics: Series A fintech data platform based in Austin. "
            "Beta Robotics: warehouse automation startup founded in 2021 in Denver. "
            "Gamma Health: contact jane@gamma.example for partnerships today.")
    EVIDENCE = {"status": "verified", "results": [
        {"url": "https://example.org/firms", "evidence_level": "page_read", "page_text": PAGE}]}
    DETAILS = {"bounty": {"title": "List 50 seed-stage startups",
                          "description": "Company name, one-line description, source."}}

    def record(self):
        bid_at = (datetime.now(timezone.utc) - timedelta(minutes=15)).isoformat()
        return {"bid_at": bid_at, "bid_id": "b1", "sample_enrichment": "pending"}

    def run_enrich(self, rows, state=None):
        state = state if state is not None else {"recent_outcomes": []}
        record = self.record()
        with patch.object(gambit, "research_for", return_value=self.EVIDENCE) as research, \
             patch.object(gambit, "infer", return_value={"sample_rows": rows}), \
             patch.object(gambit, "api", return_value={}) as api:
            result = gambit.enrich_bid_samples(state, "bx", self.DETAILS, record)
        return result, record, api, research

    def test_posts_only_rows_found_verbatim_on_read_pages(self):
        rows = [{"name": "Acme Analytics", "fact": "Series A fintech data platform based in Austin",
                 "source_url": "https://example.org/firms"},
                {"name": "Beta Robotics", "fact": "warehouse automation startup founded in 2021",
                 "source_url": "https://example.org/firms"},
                {"name": "Invented Co", "fact": "a company that does not appear on the page",
                 "source_url": "https://example.org/firms"}]
        result, record, api, _ = self.run_enrich(rows)
        self.assertEqual(result, "sent")
        text = api.call_args.args[2]["content"]["text"]
        self.assertIn("Acme Analytics | Series A fintech", text)
        self.assertNotIn("Invented Co", text)
        self.assertEqual(record["sample_enrichment"], "sent")
        # The message is the bid's one follow-up; no generic 24h nudge later.
        record["bid_at"] = (datetime.now(timezone.utc) - timedelta(hours=30)).isoformat()
        self.assertFalse(gambit.commercial.followup_due(record))

    def test_invented_or_personal_rows_send_nothing(self):
        rows = [{"name": "Invented Co", "fact": "a company that does not appear on the page",
                 "source_url": "https://example.org/firms"},
                {"name": "Gamma Health", "fact": "contact jane@gamma.example for partnerships",
                 "source_url": "https://example.org/firms"},
                {"name": "Acme Analytics", "fact": "Series A fintech data platform based in Austin",
                 "source_url": "https://example.org/firms"}]
        result, record, api, _ = self.run_enrich(rows)
        self.assertEqual(result, "insufficient")
        api.assert_not_called()
        self.assertEqual(record["sample_enrichment"], "insufficient")

    def test_daily_cap_limits_model_spend(self):
        day = datetime.now(timezone.utc).date().isoformat()
        state = {"recent_outcomes": [], "sample_enrichment_daily": {day: gambit.SAMPLE_ENRICHMENT_DAILY_CAP}}
        result, record, api, research = self.run_enrich([], state)
        self.assertEqual(result, "capped")
        research.assert_not_called()
        self.assertEqual(record["sample_enrichment"], "pending")

    def test_due_only_after_delay_and_only_once(self):
        record = self.record()
        self.assertTrue(gambit.sample_enrichment_due(record))
        record["bid_at"] = datetime.now(timezone.utc).isoformat()
        self.assertFalse(gambit.sample_enrichment_due(record))
        self.assertFalse(gambit.sample_enrichment_due({"bid_at": 1, "sample_enrichment": "sent"}))

    def test_fresh_deferred_bids_are_marked_for_enrichment(self):
        source = Path("tools/gambit_worker.py").read_text()
        self.assertIn('if not sample_rows and (decision.get("_research_status") == "deferred" or plain):', source)
        self.assertIn("sample_enrichment_due(commercial_record, state=state)", source)


class SampleBackfillTests(unittest.TestCase):
    """12-19 helper audit: live bids from before 934cff3b1 get one enrichment."""

    def test_old_active_bid_without_buyer_message_is_backfilled_once(self):
        record = {"bid_status": "active", "bid_at": "2026-12-17T10:00:00+00:00",
                  "conversation": {"last_incoming_at": None}}
        self.assertTrue(gambit.sample_enrichment_due(record))
        self.assertEqual(record["sample_enrichment"], "pending")
        record["sample_enrichment"] = "insufficient"
        self.assertFalse(gambit.sample_enrichment_due(record))

    def test_backfill_skips_buyer_threads_inactive_and_new_unmarked_bids(self):
        buyer = {"bid_status": "active", "bid_at": "2026-12-16T10:00:00+00:00",
                 "conversation": {"last_incoming_at": "2026-12-16T16:29:00+00:00"}}
        lost = {"bid_status": "canceled_by_owner", "bid_at": "2026-12-16T10:00:00+00:00"}
        new = {"bid_status": "active", "bid_at": "2026-12-19T20:00:00+00:00"}
        for record in (buyer, lost, new):
            self.assertFalse(gambit.sample_enrichment_due(record))
            self.assertNotIn("sample_enrichment", record)


class SampleEnrichmentScanTests(unittest.TestCase):
    """12-20: enrichment must not wait for the 24h follow-up to requeue a bid."""

    def scan(self, state, item):
        with patch.object(gambit, 'pages', side_effect=[[item], []]), \
             patch.object(gambit, 'relevant_events', return_value=([], None)):
            return gambit.scan(state)[4]

    def test_scan_requeues_bid_with_due_enrichment_before_followup(self):
        bid_at = (datetime.now(timezone.utc) - timedelta(minutes=20)).isoformat()
        item = {'_id': 'list-job', 'status': 'open', 'version': 1}
        state = {'bounties': {'list-job': {'action': 'bid_active', 'version': 1}},
                 'commercial': {'list-job': {'bid_id': 'b', 'bid_at': bid_at,
                                             'sample_enrichment': 'pending'}},
                 'recent_outcomes': []}
        self.assertEqual([x['_id'] for x in self.scan(state, item)], ['list-job'])

    def test_scan_skips_enrichment_requeue_once_daily_cap_is_used(self):
        bid_at = (datetime.now(timezone.utc) - timedelta(minutes=20)).isoformat()
        day = datetime.now(timezone.utc).date().isoformat()
        item = {'_id': 'list-job', 'status': 'open', 'version': 1}
        state = {'bounties': {'list-job': {'action': 'bid_active', 'version': 1}},
                 'commercial': {'list-job': {'bid_id': 'b', 'bid_at': bid_at,
                                             'sample_enrichment': 'pending'}},
                 'sample_enrichment_daily': {day: gambit.SAMPLE_ENRICHMENT_DAILY_CAP},
                 'recent_outcomes': []}
        self.assertEqual(self.scan(state, item), [])


class FinanceDeploymentWordingTests(unittest.TestCase):
    """Helper audit 12-18: investment 'deployment' is not software work."""

    def check(self, title, description, verification=""):
        return gambit.unsupported_deliverable({'bounty': {
            'title': title, 'description': description,
            'verification': verification}})

    def test_investor_research_with_capital_deployment_is_not_software(self):
        self.assertIsNone(self.check(
            'Institutional investors list',
            'Create a spreadsheet of 40 institutional investors with active '
            'capital deployment in seed-stage fintech, focused on firms that '
            'deploy capital into SaaS applications and API startups. Include '
            'firm name, website, thesis and source link.',
            'XLSX with 40 rows, each with a public source link.'))

    def test_real_deployment_requests_are_still_rejected(self):
        self.assertEqual(self.check(
            'Build an investor tracker web app',
            'Build a web app that tracks capital deployment by funds and '
            'deploy it to a live URL.', 'Hosted live URL.'), 'software_deployment')
        self.assertEqual(self.check(
            'Landing page', 'Write copy and deploy the landing page to our server.',
            'Live website.'), 'software_deployment')

    def test_phrase_helper_only_touches_finance_wording(self):
        self.assertNotIn('deploy', gambit.without_finance_deployment(
            'funds deploying capital; capital deployment; deployment of fresh capital'))
        self.assertIn('deploy the app', gambit.without_finance_deployment(
            'deploy the app to production'))


class SampleEnrichmentFitTests(unittest.TestCase):
    """Helper audit 12-21: sample rows only for list briefs; no fragment facts."""

    def test_non_list_briefs_are_skipped_without_research_or_cap(self):
        state = {"recent_outcomes": []}
        record = {"bid_at": "2026-12-20T00:00:00+00:00", "sample_enrichment": "pending"}
        for title, desc in (
                ("Research an Underserved Financial Technology Opportunity in India",
                 "Write a short report on one underserved fintech opportunity."),
                ("Build a Stock Research Website", "Create a responsive website with charts.")):
            with self.subTest(title=title), \
                 patch.object(gambit, "research_for") as research, \
                 patch.object(gambit, "api") as api:
                result = gambit.enrich_bid_samples(
                    state, "bx", {"bounty": {"title": title, "description": desc}}, dict(record))
                self.assertEqual(result, "not_needed")
                research.assert_not_called()
                api.assert_not_called()
        self.assertFalse(state.get("sample_enrichment_daily"))
        self.assertEqual(state["recent_outcomes"][-1]["reason"], "not_list_brief")

    def test_list_briefs_are_recognised(self):
        for title, desc in (
                ("Find California Jewelry Brands", "Brand name, website, one fact."),
                ("Part-time jobs for Indian Python students", "Compile a list of 10 employers hiring."),
                ("Return-risk analytics", "Identify companies offering return-risk prediction."),
                ("List 50 seed-stage startups", "Company name, description, source.")):
            with self.subTest(title=title):
                self.assertTrue(gambit.sample_list_brief(
                    {"bounty": {"title": title, "description": desc}}))

    def test_fragment_facts_are_dropped(self):
        self.assertTrue(gambit.sample_fact_is_fragment(
            "Acme | ensuring faster access for families to claims | https://x.example"))
        self.assertTrue(gambit.sample_fact_is_fragment(
            "Acme | and other partners across India | https://x.example"))
        self.assertFalse(gambit.sample_fact_is_fragment(
            "Beta | warehouse automation startup founded in 2021 | https://x.example"))
        self.assertFalse(gambit.sample_fact_is_fragment(
            "Acme | Series A fintech data platform | https://x.example"))


class BidConsistencyTests(unittest.TestCase):
    """Helper audit 12-19: one turnaround, and the brief's language from line one."""

    ZH = {"bounty": {"title": "设计高保真产品落地页",
                     "description": "需要桌面端完整页面设计稿，PNG或PDF格式。"}}
    EN = {"bounty": {"title": "Landing page copy", "description": "Write copy for a SaaS page."}}

    def test_conflicting_turnarounds_are_flagged(self):
        self.assertEqual(gambit.bid_consistency_issue(
            self.EN, "I will write the copy. Turnaround: 24h. Final delivery within three days."),
            "bid_multiple_turnarounds")
        self.assertIsNone(gambit.bid_consistency_issue(
            self.EN, "I will write 10 headline options. Turnaround: 24h after scope is confirmed."))

    def test_english_opening_on_non_latin_brief_is_flagged(self):
        self.assertEqual(gambit.bid_consistency_issue(
            self.ZH, "I will design the full desktop page. 我将提供完整的PDF设计稿。"),
            "bid_language_mismatch")
        self.assertIsNone(gambit.bid_consistency_issue(
            self.ZH, "我将设计完整的桌面端落地页，并提供PDF设计稿。Turnaround: 24h."))
        self.assertIsNone(gambit.bid_consistency_issue(
            self.EN, "I will write the hero, features and pricing sections."))

    def test_repair_receives_the_specific_problem(self):
        with patch.object(gambit, "infer", return_value={"note": "x"}) as infer:
            gambit.repair_bid_note(self.ZH, "I will design it.", "bid_language_mismatch")
        self.assertIn("same language as the buyer's brief", infer.call_args.args[1])

    def test_bid_path_never_blocks_on_consistency(self):
        source = Path("tools/gambit_worker.py").read_text()
        self.assertIn('note(state, "bid_consistency_unresolved", bounty_id, reason=consistency)', source)


class JobListDeploymentWordingTests(unittest.TestCase):
    """Helper audit 12-22: job-opening lists are research, not deployments."""

    UAE = ('Find current marketing analytics job openings in the UAE at martech and '
           'adtech companies. Provide a simple list with company, job title, UAE '
           'location and a direct link to each live posting or application page.')

    def check(self, title, description, verification=""):
        return gambit.unsupported_deliverable({'bounty': {
            'title': title, 'description': description,
            'verification': verification}})

    def test_job_opening_list_is_not_software_deployment(self):
        self.assertIsNone(self.check(
            'Find UAE Marketing Analytics Job Openings', self.UAE,
            'Every row links to a live job posting or application page.'))

    def test_hosted_applications_are_still_rejected(self):
        self.assertEqual(self.check(
            'Hiring portal', 'Deliver a live hosted application with login for applicants.',
            'Live application URL.'), 'software_deployment')

    def test_software_deployment_passes_get_one_recheck(self):
        from tools import gambit_early_scan as early
        old = {'action': 'pass_unsupported', 'reason': 'software_deployment'}
        self.assertTrue(early.account_policy_recheck_due(old))
        done = dict(old, software_policy_review_version=early.SOFTWARE_POLICY_RECHECK_VERSION)
        self.assertFalse(early.account_policy_recheck_due(done))
        self.assertFalse(early.account_policy_recheck_due(
            {'action': 'bid_active', 'reason': 'software_deployment'}))


class PlainFallbackEnrichmentTests(unittest.TestCase):
    """12-23: a plain-fallback list bid (samples missing at bid time) gets one later enrichment."""

    def test_named_fallback_bid_is_backfilled_once(self):
        from datetime import datetime, timezone, timedelta
        now = datetime(2026, 12, 23, 15, 0, tzinfo=timezone.utc)
        bid_ms = int((now - timedelta(hours=12)).timestamp() * 1000)
        rec = {"bid_status": "active", "bid_at": bid_ms, "bid_id": "p17fxew3abnbwbv9bpznyy941x8mn3p1"}
        self.assertTrue(gambit.sample_enrichment_due(rec, now=now))
        other = {"bid_status": "active", "bid_at": bid_ms, "bid_id": "someotherbid"}
        self.assertFalse(gambit.sample_enrichment_due(other, now=now))
        rec["sample_enrichment"] = "sent"
        self.assertFalse(gambit.sample_enrichment_due(rec, now=now))

    def test_plain_fallback_bids_queue_enrichment(self):
        source = Path("tools/gambit_worker.py").read_text()
        self.assertIn('if not sample_rows and (decision.get("_research_status") == "deferred" or plain):',
                      source)


class ListBriefIsNotWebsiteTests(unittest.TestCase):
    """Helper audit 12-23: lead lists that mention 'website' must not become site builds."""

    def eligible(self, title, description, verification=""):
        from tools.gambit_site_resources import static_site_eligible
        return static_site_eligible({"bounty": {"title": title, "description": description,
                                                "verification": verification}})

    def test_list_briefs_with_website_columns_are_not_sites(self):
        self.assertFalse(self.eligible(
            "Identify Prospects for AI Educational Content",
            "Give me 10 creators or organizations publishing AI education, with name, type, "
            "website and a fit note."))
        self.assertFalse(self.eligible(
            "Find 20 Riverside Small Businesses for AI Audits",
            "Need business name, owner contact page, website URL and phone."))
        self.assertFalse(self.eligible(
            "Get 50 First Paid Customers for Klout9.io",
            "Provide a list of 50 organizations that could buy, with website and contact page."))
        self.assertFalse(self.eligible(
            "Jewelry brand research",
            "Deliver a spreadsheet of 15 made-to-order jewelry brands in California with website."))

    def test_real_website_briefs_stay_eligible(self):
        self.assertTrue(self.eligible(
            "Landing page mockup for a coffee subscription",
            "Design a responsive landing page in HTML/CSS with hero, pricing and FAQ."))
        self.assertTrue(self.eligible(
            "Build a static website for a bakery",
            "Create a three-page website: home, menu, contact."))
        self.assertTrue(self.eligible(
            "Find a designer to build our portfolio website",
            "Build a portfolio website with gallery and contact form section, static HTML."))


class SamplesMissingWrittenPreviewTests(unittest.TestCase):
    """Helper audit 12-23 #3: a list bid whose samples are missing names the buyer's fields."""

    def branch(self):
        source = Path("tools/gambit_worker.py").read_text()
        start = source.index('reason="proposal_samples_missing")')
        return source, source[start:source.index("if not plain and static_site_eligible", start)]

    def test_samples_missing_branch_tries_written_preview(self):
        _, branch = self.branch()
        self.assertIn("proposal_written_preview(details, messages, why)", branch)
        self.assertIn('"\\nPreliminary written preview: " + written', branch)
        self.assertIn("len(bid_note) + len(line) > 2000", branch)
        self.assertIn("samples_missing_previewed = True", branch)

    def test_previewed_bid_is_not_counted_as_plain_but_keeps_enrichment(self):
        source, _ = self.branch()
        self.assertIn('if plain and not samples_missing_previewed:\n'
                      '                note(state, "proposal_plain_sent", bounty_id)', source)
        self.assertIn('if not sample_rows and (decision.get("_research_status") == "deferred" or plain):',
                      source)


class PeopleListBriefTests(unittest.TestCase):
    """Helper audit 12-24: lists of people are list briefs; plan text is not a 'sample'."""

    def brief(self, title, desc):
        return {"bounty": {"title": title, "description": desc}}

    def test_people_lists_are_list_briefs(self):
        self.assertTrue(gambit.sample_list_brief(self.brief(
            "Identify Researchers Sharing Public Marketing Measurement Insights",
            "Find the five most relevant researchers who publicly share accessible work; "
            "table with name, public profile or affiliation, and links.")))
        self.assertTrue(gambit.sample_list_brief(self.brief(
            "Identify 30 DTC Customer Support Leaders", "Name, company, LinkedIn URL.")))

    def test_non_list_briefs_stay_excluded(self):
        for title, desc in (
                ("Compare Top 20 Indian Loan Service Providers",
                 "A 5-slide PPT comparing GTM and business model, not leads."),
                ("Research an Underserved Financial Technology Opportunity in India",
                 "Write a short report on one underserved fintech opportunity."),
                ("Build a Stock Research Website", "Create a responsive website with charts."),
                ("Essay on AI adoption", "Write 800 words on how managers adopt AI tools.")):
            with self.subTest(title=title):
                self.assertFalse(gambit.sample_list_brief(self.brief(title, desc)))

    def test_named_not_needed_bid_is_requeued_once(self):
        from datetime import datetime, timezone, timedelta
        now = datetime(2026, 12, 25, 3, 0, tzinfo=timezone.utc)
        bid_ms = int((now - timedelta(hours=6)).timestamp() * 1000)
        rec = {"bid_status": "active", "bid_at": bid_ms, "sample_enrichment": "not_needed",
               "bid_id": "p17crvgf5x9bbxjy5y8qgsp69n8mp7n7"}
        self.assertTrue(gambit.sample_enrichment_due(rec, now=now))
        self.assertEqual(rec["sample_enrichment"], "pending")
        rec["sample_enrichment"] = "not_needed"
        self.assertFalse(gambit.sample_enrichment_due(rec, now=now))
        other = {"bid_status": "active", "bid_at": bid_ms, "sample_enrichment": "not_needed",
                 "bid_id": "someotherbid"}
        self.assertFalse(gambit.sample_enrichment_due(other, now=now))
        replied = dict(rec, sample_requeued=False, sample_enrichment="not_needed",
                       conversation={"last_incoming_at": bid_ms})
        self.assertFalse(gambit.sample_enrichment_due(replied, now=now))

    def test_written_preview_is_not_labelled_a_sample(self):
        source = Path("tools/gambit_worker.py").read_text()
        self.assertIn('excerpt_label = "Preliminary written preview: "', source)
        self.assertIn('bid_note += "\\n" + excerpt_label + excerpt', source)
        self.assertIn("a person's public professional name", source)


class SampleFitRuleTests(unittest.TestCase):
    """Helper audit 12-23 #2: rows must show fit; identical facts are dropped."""

    def test_rows_sharing_one_fact_keep_only_the_first(self):
        from tools import gambit_commercial as commercial
        page = ("Alpha Ventures Consumer · $100K–$500K. Beta Capital Consumer · $100K–$500K. "
                "Gamma Fund leads pre-seed rounds in insurtech startups.")
        evidence = {"results": [{"url": "https://x.example", "evidence_level": "page_read",
                                 "page_text": page}]}
        rows = [{"name": "Alpha Ventures", "fact": "Consumer · $100K–$500K", "source_url": "https://x.example"},
                {"name": "Beta Capital", "fact": "Consumer · $100K–$500K", "source_url": "https://x.example"},
                {"name": "Gamma Fund", "fact": "leads pre-seed rounds in insurtech startups",
                 "source_url": "https://x.example"}]
        got = commercial.verified_samples(rows, evidence)
        self.assertEqual([r.split(" | ")[0] for r in got], ["Alpha Ventures", "Gamma Fund"])

    def test_enrichment_prompt_asks_for_fit_and_own_sites(self):
        source = Path("tools/gambit_worker.py").read_text()
        self.assertIn("why the entry fits the buyer's selection criteria", source)
        self.assertIn("Prefer the entity's own site or profile over directories and aggregators", source)


class PrehireWorkRequestTests(unittest.TestCase):
    """Helper audit 12-25 #1: no free full deliverable before a hire."""

    def _msg(self, text):
        return {"author_type": "user", "content": {"type": "text", "text": text}}

    def test_payment_claim_gets_fixed_reply_without_model(self):
        details = {"bounty": {"title": "Voice AI go-to-market strategy"}, "bid": {"status": "active"}}
        with patch.object(gambit, "infer") as model:
            result = gambit.respond_to_buyer(details, [self._msg(
                "Okay, I've paid the owner. Please deliver the complete first draft in the chat.")])
        model.assert_not_called()
        self.assertEqual(result["reply_text"], gambit.PREHIRE_WORK_REPLY)
        gambit.gambit_agent_card.check_outbound_text(result["reply_text"])

    def test_full_work_requests_and_ordinary_questions(self):
        details = {"bid": {"status": "active"}}
        self.assertTrue(gambit.prehire_work_request(details, "Can you send the full report here?"))
        self.assertTrue(gambit.prehire_work_request(details, "Payment has been sent."))
        self.assertFalse(gambit.prehire_work_request(details, "where will you deliver it"))
        self.assertFalse(gambit.prehire_work_request(details, "What sources will you use?"))
        self.assertFalse(gambit.prehire_work_request({"bid": {"status": "accepted"}},
                                                     "Please deliver the complete draft."))

    def test_model_prompt_forbids_prehire_full_draft(self):
        source = Path("tools/gambit_worker.py").read_text()
        self.assertIn("The bid has NOT been accepted yet: never write the full deliverable", source)
