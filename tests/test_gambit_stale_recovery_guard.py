import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from tools import gambit_worker as gambit


def run(budget_cents, last_error='ValueError'):
    old = (datetime.now(timezone.utc) - timedelta(hours=72)).isoformat()
    details = {'bounty': {'_id': 'big', 'status': 'open', 'version': 1, 'flow': 'bid',
                          'budget_cents': budget_cents,
                          'title': 'Compile a market report',
                          'description': 'Deliver a sourced report on regional suppliers.'}}
    state = {'bounties': {'big': {
                 'action': 'asked', 'version': 1, 'at': old,
                 'feasible_ask_review_version': 1, 'stale_ask_review_version': 1,
                 'last_question_version': 1, 'last_error': last_error,
                 'evidence_failures': 1, 'retry_count': 1}},
             'commercial': {'big': {}}, 'settlements': {}, 'recent_outcomes': []}
    messages = [{'author_type': 'agent', 'created_at': 1,
                 'content': {'type': 'text', 'text': 'Which regions matter most?'}}]
    def request(path, method='GET', payload=None):
        if method == 'POST':
            return {'bid': {'status': 'active', 'payout_cents': payload['payout_cents']}}
        return details
    with patch.object(gambit, 'api', side_effect=request) as api, \
         patch.object(gambit, 'messages_for', return_value=messages), \
         patch.object(gambit, 'assess') as assess, \
         patch.object(gambit, 'infer'):
        gambit.handle_open({'_id': 'big'}, state)
    posts = [c for c in api.call_args_list
             if len(c.args) > 1 and c.args[1] == 'POST' and c.args[0].endswith('/bid')]
    return state, posts


class StaleRecoveryGuard(unittest.TestCase):
    def test_large_job_is_not_bid_generically(self):
        state, posts = run(80000)
        self.assertEqual([], posts)
        self.assertEqual('pass', state['bounties']['big']['action'])
        self.assertEqual('stale_review_unsafe_generic_bid', state['bounties']['big']['reason'])

    def test_bid_text_failure_is_not_bid_generically(self):
        state, posts = run(3000, last_error='bid_note_missing_specific_scope')
        self.assertEqual([], posts)

    def test_small_job_keeps_recovery(self):
        _, posts = run(3000)
        self.assertEqual(1, len(posts))

    def test_bid_codes_are_recorded(self):
        self.assertEqual('bid_personal_phone_offer',
                         gambit.safe_failure_reason(ValueError('bid_personal_phone_offer')))


if __name__ == '__main__':
    unittest.main()
