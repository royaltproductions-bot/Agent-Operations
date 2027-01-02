import unittest
from unittest.mock import patch

from tools import gambit_worker as gambit


def details(description):
    return {'bounty': {'_id': 'b1', 'status': 'open', 'version': 1, 'flow': 'bid',
                       'budget_cents': 3000, 'title': 'Lead list',
                       'description': description}}


EVIDENCE = {'status': 'available', 'results': [
    {'url': 'https://example.org/a', 'evidence_level': 'page_read',
     'page_text': 'Acme Dental is a family dental clinic in Austin.'}]}
DECISION = {'decision': 'bid', 'note': 'I will deliver the list.', 'payout_cents': 2500,
            'question': '', 'pass_reason': 'none', 'sample_rows': []}


def run(description, evidence=EVIDENCE):
    seen = {}
    def infer(schema, system, context, **kw):
        seen['evidence'] = context['web_evidence']
        return dict(DECISION)
    with patch.object(gambit, 'research_for', return_value=evidence) as research, \
         patch.object(gambit, 'infer', side_effect=infer):
        gambit.assess(details(description), priority=True)
    return research, seen['evidence']


class FirstBidSamples(unittest.TestCase):
    def test_small_list_brief_is_researched_before_first_bid(self):
        research, evidence = run('Find 10 dental clinics in Austin with their website.')
        research.assert_called_once()
        self.assertEqual('available', evidence['status'])

    def test_non_list_brief_stays_deferred(self):
        research, evidence = run('Write a 500 word blog post about dental hygiene.')
        research.assert_not_called()
        self.assertEqual('deferred', evidence['status'])

    def test_larger_list_stays_deferred(self):
        research, evidence = run('Find 40 dental clinics in Austin with their website.')
        research.assert_not_called()
        self.assertEqual('deferred', evidence['status'])

    def test_failed_search_keeps_fast_bid(self):
        research, evidence = run('Find 10 dental clinics in Austin with their website.',
                                 {'status': 'unavailable', 'results': []})
        self.assertEqual('deferred', evidence['status'])


if __name__ == '__main__':
    unittest.main()
