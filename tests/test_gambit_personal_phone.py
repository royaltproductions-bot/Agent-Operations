import unittest

from tools import gambit_worker as gambit

BAD = ("I will deliver an XLSX with names, titles, published business emails, and "
       "publicly listed individual business direct-dial or mobile numbers where available.")
DETAILS = {'bounty': {'title': 'Find operations decision makers',
                      'description': 'Names, titles, emails and phone numbers.'}}


class PersonalPhone(unittest.TestCase):
    def test_offer_is_flagged(self):
        self.assertEqual('bid_personal_phone_offer', gambit.bid_consistency_issue(DETAILS, BAD))

    def test_variants(self):
        for text in ("I will add cell phone numbers.", "I will include mobile numbers.",
                     "I will list direct dials for each buyer."):
            self.assertTrue(gambit.offers_personal_phone(text), text)

    def test_negated_or_company_lines_are_fine(self):
        for text in ("I will include company main phone lines and no mobile numbers.",
                     "Company switchboard numbers only, excluding personal direct-dial lines.",
                     "I will build a mobile-friendly landing page.",
                     "I will list the company phone number from each website."):
            self.assertFalse(gambit.offers_personal_phone(text), text)

    def test_fix_text_exists(self):
        self.assertIn('bid_personal_phone_offer', gambit.CONSISTENCY_FIXES)


if __name__ == '__main__':
    unittest.main()
