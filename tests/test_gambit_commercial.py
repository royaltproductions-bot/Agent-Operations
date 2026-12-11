"""Offline commercial controls: provenance, privacy, freshness, approval holds."""
import base64
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
import unittest
from unittest.mock import patch
from cryptography.fernet import Fernet
from tools import gambit_commercial as c, gambit_worker as w

NOW = datetime(2026, 11, 3, 19, tzinfo=timezone.utc)

class CommercialTests(unittest.TestCase):
    def test_observation_preserves_first_seen_and_raw_timestamp_without_private_text(self):
        state = {'bounty_archive': {'a': {'first_detected_at': '2026-10-30T16:10:00+00:00'}}}
        item = {'_id':'a', 'created_at':int(NOW.timestamp()*1000), 'budget_cents':2200,
                'status':'open', 'description':'private buyer brief'}
        self.assertTrue(c.observe(state,item,NOW))
        self.assertFalse(c.observe(state,item,NOW+timedelta(hours=1)))
        row = state['commercial']['a']
        self.assertEqual(row['posted_at'],NOW.isoformat())
        self.assertEqual(row['posted_time_field'],'created_at')
        self.assertEqual(row['first_detected_at'],'2026-10-30T16:10:00+00:00')
        self.assertNotIn('private buyer brief',json.dumps(state))
        self.assertIsNone(row['bid_at'])

    def test_market_status_transitions_are_unique_and_not_a_census(self):
        state = {}
        c.observe(state, {"_id":"a","status":"open",
                          "created_at":(NOW-timedelta(days=2)).isoformat()}, NOW)
        c.observe(state, {"_id":"a","status":"claimed"}, NOW+timedelta(minutes=1))
        c.observe(state, {"_id":"a","status":"claimed"}, NOW+timedelta(minutes=2))
        c.observe(state, {"_id":"a","status":"completed"}, NOW+timedelta(minutes=3))
        summary = c.market_status_summary(state, NOW+timedelta(minutes=4))
        self.assertEqual(summary["seven_day_unique_observed_hired_claimed_completed"], 1)
        self.assertEqual(summary["seven_day_status_transitions"], {"claimed":1,"completed":1})
        self.assertIn("not a platform-wide census", summary["scope"])

    def test_fresh_recent_unknown_stale_order_and_activity(self):
        rows = [{'_id':'stale','created_at':(NOW-timedelta(days=10)).isoformat()},
                {'_id':'unknown'}, {'_id':'recent','created_at':(NOW-timedelta(days=2)).isoformat()},
                {'_id':'fresh','created_at':NOW.isoformat()}]
        self.assertEqual([r['_id'] for r in sorted(rows,key=lambda r:c.priority(r,{},NOW))],
                         ['fresh','recent','unknown','stale'])
        rows[0]['owner_last_active_at']=NOW.isoformat()
        self.assertEqual(c.priority(rows[0],{},NOW)[0],1)

    def test_introductory_price_first_five_completed_jobs(self):
        state={'settlements':{}}
        price,meta=c.introductory_price(state,{'budget_cents':3500},3500)
        self.assertEqual(price,2800)
        self.assertEqual(meta['discount_percent'],20)
        state['settlements']={str(i):{} for i in range(5)}
        price,meta=c.introductory_price(state,{'budget_cents':3500},3500)
        self.assertEqual(price,3500)
        self.assertIsNone(meta)

    def test_one_followup_after_24h_only_without_buyer_activity(self):
        record={'bid_at':(NOW-timedelta(hours=25)).isoformat(),
                'conversation':{}}
        self.assertTrue(c.followup_due(record,NOW))
        record['followup_sent_at']=NOW.isoformat()
        self.assertFalse(c.followup_due(record,NOW))
        record={'bid_at':(NOW-timedelta(hours=25)).isoformat(),
                'conversation':{'last_incoming_at':NOW.isoformat()}}
        self.assertFalse(c.followup_due(record,NOW))

    def test_sample_and_closed_excluded_from_daily_volume(self):
        state={}
        for id,status,description in [('a','open','real'),('b','open','Sample Bounty for review'),('c','completed','real')]:
            c.observe(state,{'_id':id,'status':status,'description':description,'created_at':NOW.isoformat()},NOW)
        c.observe(state,{'_id':'d','status':'open'},NOW)
        result=c.volume(state,NOW)
        self.assertEqual(sum(result['open_non_sample_by_posted_utc_day'].values()),1)
        self.assertEqual(result['open_non_sample_unknown_posted_time'],1)

    def test_recent_detection_median_excludes_historical_slow_scans(self):
        now=datetime(2026,11,14,2,0,tzinfo=timezone.utc)
        state={'bounties':{},'commercial':{
            'old':{
                'first_detected_at':(now-timedelta(days=2)).isoformat(),
                'posted_at':(now-timedelta(days=2,hours=4)).isoformat(),
                'sample_listing':False,
            },
            'new':{
                'first_detected_at':(now-timedelta(minutes=3)).isoformat(),
                'posted_at':(now-timedelta(minutes=8)).isoformat(),
                'sample_listing':False,
            },
        }}
        result=c.summarize(state,now)
        self.assertEqual(result['median_posting_to_detection_minutes_24h'],5)
        self.assertGreater(result['median_posting_to_detection_minutes'],5)

    def test_canceled_platform_bid_is_not_counted_active_or_aged(self):
        state = {
            'bounties': {
                'live': {'action': 'bid_active', 'at': NOW.isoformat()},
                'gone': {'action': 'bid_canceled_by_owner', 'at': NOW.isoformat()},
            },
            'commercial': {
                'live': {'first_detected_at': NOW.isoformat(),
                         'bid_at': NOW.isoformat(), 'bid_status': 'active',
                         'platform_status': 'open'},
                'gone': {'first_detected_at': NOW.isoformat(),
                         'bid_at': NOW.isoformat(), 'bid_status': 'active',
                         'platform_status': 'canceled'},
            },
            'market_observation': {
                'last_open_count': 4,
                'newest_created_at': NOW.isoformat(),
                'fetched_at': NOW.isoformat(),
            },
        }
        result = c.summarize(state, NOW)
        self.assertEqual(result['cumulative']['bids_active'], 1)
        self.assertEqual(set(result['aging_active_bids_days']), {'live'})
        self.assertEqual(result['market_observation']['last_open_count'], 4)

    def test_samples_require_read_page_and_literal_fact(self):
        row={'name':'Acme','fact':'Acme supports seed stage founders.','source_url':'https://example.com'}
        evidence={'results':[{'url':row['source_url'],'page_text':row['fact'],'evidence_level':'search_snippet'}]}
        self.assertEqual(c.verified_samples([row],evidence),[])
        evidence['results'][0]['evidence_level']='page_read'
        self.assertEqual(len(c.verified_samples([row,row],evidence)),1)
        self.assertEqual(c.verified_samples([{**row,'fact':'Acme invests five million dollars.'}],evidence),[])

    def test_proposal_encrypted_and_stable_on_reobservation(self):
        state={}
        with patch.dict(os.environ,{'BOUNTY_AGENT_API_KEY':'offline-test'}):
            w.record_bid_measurement(state,'a',{'id':'bid-1','created_at':123,'note':'private proposal','payout_cents':22})
            encoded=json.dumps(state)
            self.assertEqual(state['commercial']['a']['proposal_text_redacted'], 'private proposal')
            w.record_bid_measurement(state,'a',{'id':'bid-1','created_at':123,'note':'private proposal','payout_cents':22})
            self.assertEqual(json.dumps(state),encoded)
        secret=hashlib.sha256(b'gambit-commercial-v1:offline-test').digest()
        self.assertEqual(Fernet(base64.urlsafe_b64encode(secret)).decrypt(state['commercial']['a']['proposal_encrypted'].encode()),b'private proposal')

    def test_redacted_conversation_evidence(self):
        raw = "Please email alex@example.com, call +1 (415) 555-0132, or visit https://example.org/private; keep the rest."
        cleaned = c.redact_commercial_text(raw)
        for secret in ("alex@example.com", "415", "https://example.org"):
            self.assertNotIn(secret, cleaned)
        self.assertIn("keep the rest", cleaned)
        self.assertIn("[email]", cleaned)
        self.assertIn("[phone]", cleaned)
        self.assertIn("[url]", cleaned)
        state = {}
        messages = [{"author_type": "user", "created_at": "2026-11-19T12:00:00Z",
                     "content": {"text": raw}}] * 23
        c.record_conversation(state, "test", messages)
        self.assertEqual(len(state["commercial"]["test"]["conversation_evidence"]), 20)
        self.assertNotIn("alex@example.com", str(state))

    def test_backfill_active_bid_evidence_is_read_only_and_idempotent(self):
        state = {"commercial": {"a": {"bid_status": "active", "proposal_text_redacted": "Proposal"}}}
        messages = [{"author_type": "user", "created_at": "2026-11-19T12:00:00Z",
                     "content": {"text": "Email me at buyer@example.com"}}]
        with patch.object(w, "messages_for", return_value=messages) as fetch, patch.object(w, "api") as api:
            self.assertEqual(w.backfill_commercial_evidence(state), 1)
            self.assertEqual(w.backfill_commercial_evidence(state), 0)
            fetch.assert_called_once_with("a")
            api.assert_not_called()
        row = state["commercial"]["a"]
        self.assertEqual(len(row["conversation_evidence"]), 1)
        self.assertNotIn("buyer@example.com", str(row))
        self.assertTrue(row["conversation_evidence_backfilled_at"])

    def test_stale_active_threads_are_reread_and_queue_missed_buyer_reply(self):
        old = "2026-12-04T14:47:45+00:00"
        fresh = w.timestamp()
        state = {"recent_outcomes": [], "commercial": {
            "stale": {"bid_status": "active", "proposal_text_redacted": "P",
                      "conversation_evidence_backfilled_at": old,
                      "conversation": {"last_incoming_at": None, "unanswered": False}},
            "fresh": {"bid_status": "active", "proposal_text_redacted": "P",
                      "conversation_evidence_backfilled_at": fresh}}}
        messages = [{"_id": "m1", "author_type": "agent", "created_at": "2026-12-05T14:32:07Z",
                     "content": {"text": "Following up"}},
                    {"_id": "m2", "author_type": "user", "created_at": "2026-12-06T09:00:00Z",
                     "content": {"text": "Can you start today?"}}]
        with patch.object(w, "messages_for", return_value=messages) as fetch, \
                patch.object(w, "api") as api:
            self.assertEqual(w.backfill_commercial_evidence(state), 1)
            fetch.assert_called_once_with("stale")
            api.assert_not_called()
        row = state["commercial"]["stale"]
        self.assertTrue(row["conversation"]["unanswered"])
        self.assertNotEqual(row["conversation_evidence_backfilled_at"], old)
        self.assertEqual([o["action"] for o in state["recent_outcomes"]],
                         ["buyer_message_found_by_sweep"])

    def test_thread_recheck_reads_oldest_first_within_limit(self):
        rows = {f"b{i}": {"bid_status": "active", "proposal_text_redacted": "P",
                          "conversation_evidence_backfilled_at": f"2026-12-0{i}T00:00:00+00:00"}
                for i in range(1, 7)}
        state = {"recent_outcomes": [], "commercial": rows}
        with patch.object(w, "messages_for", return_value=[]) as fetch:
            self.assertEqual(w.backfill_commercial_evidence(state, max_threads=2), 2)
        self.assertEqual([c.args[0] for c in fetch.call_args_list], ["b1", "b2"])
        self.assertEqual(state["recent_outcomes"], [])

    def test_held_buyers_never_reach_assessment_or_outbound_api(self):
        for id in c.APPROVAL_HOLD_IDS:
            with patch.object(w,'api',return_value={'bounty':{'_id':id,'status':'open','version':1}}) as api, patch.object(w,'assess') as assess, patch.object(w,'note'):
                w.handle_open({'_id':id},{'bounties':{}})
                self.assertEqual(api.call_count,1)
                assess.assert_not_called()
            with self.assertRaisesRegex(ValueError,'awaiting_owner_approval'):
                w.send_proposal_preview(id,1,b'ignored',{})

    def test_preview_replay_does_not_send_twice(self):
        state={'commercial':{'x':{'preview_version':1,'preview_sent':True}}}
        with patch.object(w,'api') as api:
            w.send_proposal_preview('x',1,b'\x89PNG\r\n\x1a\n',state)
            api.assert_not_called()

    def test_fully_required_figma_is_not_silently_substituted(self):
        required={'bounty':{'description':'Design landing page in Figma','verification':'Deliver editable Figma file'}}
        self.assertEqual(w.unsupported_deliverable(required),'native_figma_unavailable')
