import unittest
from unittest.mock import patch

from tools import gambit_worker as gambit
from tools import gambit_commercial as commercial


def run(details):
    state = {'bounties': {'b1': {'version': 1, 'action': 'bid_active'}},
             'recent_outcomes': [], 'commercial': {'b1': {}}}
    with patch.object(gambit, 'api', return_value=details), \
         patch.object(gambit, 'infer') as infer, \
         patch.object(gambit, 'platform_active_bid_ids', return_value={'b1'}):
        gambit.reconcile_active_bids([], state)
    infer.assert_not_called()
    return state


class PlatformOutcomes(unittest.TestCase):
    def test_expiry_reason_is_recorded(self):
        state = run({'bounty': {'_id': 'b1', 'version': 1, 'status': 'canceled',
                                'cancellation_reason': 'expired', 'unclaimed_buyer': False},
                     'bid': {'status': 'active'}})
        row = state['commercial']['b1']
        self.assertEqual('expired', row['cancellation_reason'])
        self.assertEqual('expired', row['outcome'])
        self.assertFalse(row['unclaimed_buyer'])
        self.assertEqual('expired', state['bounties']['b1']['cancellation_reason'])
        self.assertEqual('expired', state['recent_outcomes'][-1].get('reason'))

    def test_not_hired_is_recorded_once(self):
        details = {'bounty': {'_id': 'b1', 'version': 2, 'status': 'claimed',
                              'not_hired': True},
                   'bid': {'status': 'active'}}
        state = run(details)
        self.assertEqual('bid_not_hired', state['bounties']['b1']['action'])
        self.assertEqual('not_hired', state['commercial']['b1']['outcome'])
        notes = [r for r in state['recent_outcomes'] if r['action'] == 'bid_not_hired']
        self.assertEqual(1, len(notes))
        with patch.object(gambit, 'api', return_value=details), \
             patch.object(gambit, 'platform_active_bid_ids', return_value={'b1'}):
            gambit.reconcile_active_bids([], state)
        notes = [r for r in state['recent_outcomes'] if r['action'] == 'bid_not_hired']
        self.assertEqual(1, len(notes))

    def test_unknown_reason_is_not_stored(self):
        state = run({'bounty': {'_id': 'b1', 'version': 1, 'status': 'canceled',
                                'cancellation_reason': 'free text from buyer'},
                     'bid': {'status': 'active'}})
        self.assertNotIn('cancellation_reason', state['commercial']['b1'])

    def test_funnel_counts_outcomes(self):
        state = run({'bounty': {'_id': 'b1', 'version': 2, 'status': 'claimed',
                                'not_hired': True},
                     'bid': {'status': 'active'}})
        counts = commercial.summarize(state)
        today = counts.get('today') or counts
        self.assertEqual(1, today.get('not_hired'))


if __name__ == '__main__':
    unittest.main()
