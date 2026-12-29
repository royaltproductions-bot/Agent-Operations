import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

from tools import gambit_commercial as commercial
from tools import gambit_worker as worker

NOW = datetime(2026, 12, 29, 2, 0, tzinfo=timezone.utc)


def iso(dt):
    return dt.isoformat()


def row(posted_days=11, bid_days=11, **extra):
    base = {"bid_status": "active",
            "posted_at": iso(NOW - timedelta(days=posted_days)),
            "bid_at": iso(NOW - timedelta(days=bid_days)),
            "followup_sent_at": iso(NOW - timedelta(days=bid_days - 1)),
            "conversation": {}}
    base.update(extra)
    return base


class ClosingNoteDue(unittest.TestCase):
    def test_due_inside_window_without_buyer_reply(self):
        self.assertTrue(commercial.closing_note_due(row(), now=NOW))
        self.assertTrue(commercial.closing_note_due(row(13.5, 13), now=NOW))

    def test_not_due_outside_window(self):
        self.assertFalse(commercial.closing_note_due(row(9, 9), now=NOW))
        self.assertFalse(commercial.closing_note_due(row(13.9, 13.9), now=NOW))

    def test_not_due_after_buyer_message_or_once_sent(self):
        r = row(conversation={"last_incoming_at": iso(NOW - timedelta(days=3))})
        self.assertFalse(commercial.closing_note_due(r, now=NOW))
        self.assertFalse(commercial.closing_note_due(row(closing_note_status="sent"), now=NOW))
        self.assertFalse(commercial.closing_note_due(row(closing_note_status="skipped"), now=NOW))
        self.assertFalse(commercial.closing_note_due(row(bid_status="canceled_by_owner"), now=NOW))

    def test_not_due_within_24h_of_last_outgoing_or_fresh_bid(self):
        r = row(last_outgoing_at=iso(NOW - timedelta(hours=5)))
        self.assertFalse(commercial.closing_note_due(r, now=NOW))
        self.assertFalse(commercial.closing_note_due(row(11, 1), now=NOW))


class SendClosingNote(unittest.TestCase):
    details = {"bounty": {"title": "Find 20 bakeries", "description": "List with name and city"}}

    def test_sends_once_and_records_codes_only(self):
        state = {"recent_outcomes": []}
        record = row()
        text = "Your list will include the city column for each bakery, as in my bid. Questions welcome, or accept the bid on TryBounty."
        with mock.patch.object(worker, "infer", return_value={"message": text}), \
             mock.patch.object(worker, "api", return_value={"_id": "m1"}) as api:
            self.assertTrue(worker.send_closing_note(state, "b1", self.details, record, "v1"))
        self.assertEqual(api.call_args[0][2]["content"]["text"], text)
        self.assertEqual(record["closing_note_status"], "sent")
        self.assertFalse(commercial.closing_note_due(record))
        self.assertEqual(state["recent_outcomes"][-1]["action"], "bid_closing_note_sent")
        self.assertNotIn("bakery", str(state["recent_outcomes"]))

    def test_empty_model_message_is_skipped_without_sending(self):
        state = {"recent_outcomes": []}
        record = row()
        with mock.patch.object(worker, "infer", return_value={"message": ""}), \
             mock.patch.object(worker, "api") as api:
            self.assertFalse(worker.send_closing_note(state, "b1", self.details, record, "v1"))
        api.assert_not_called()
        self.assertEqual(record["closing_note_status"], "skipped")
        self.assertEqual(state["recent_outcomes"][-1]["action"], "bid_closing_note_skipped")


if __name__ == "__main__":
    unittest.main()
