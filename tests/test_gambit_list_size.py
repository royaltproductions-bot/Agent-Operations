import unittest

from tools import gambit_worker as gambit


def size(title, description=""):
    return gambit.requested_list_size({"bounty": {"title": title, "description": description}})


class RequestedListSize(unittest.TestCase):
    def test_thousands_separator(self):
        self.assertEqual(1000, size("Compile 1,000 AI Consulting Business Leads in a Spreadsheet"))
        self.assertEqual(1000, size("Find 1,000 companies"))
        self.assertEqual(1000, size("x", "Research 1,000 unique businesses across the US"))

    def test_descriptive_words_before_noun(self):
        self.assertEqual(500, size("Identify 500 US-Based VLSI Design Prospects"))

    def test_existing_forms_and_non_counts(self):
        self.assertEqual(20, size("Find 20 leads"))
        self.assertEqual(500, size("x", "exactly 500 candidate records"))
        self.assertEqual(20, size("Budget $1,000 for 20 leads"))
        self.assertIsNone(size("Write a 1,000 word article"))

    def test_large_unsourced_list_is_rejected(self):
        details = {"bounty": {"title": "Compile 1,000 AI Consulting Business Leads in a Spreadsheet"}}
        self.assertEqual("bulk_research_without_sources", gambit.unsupported_deliverable(details))


if __name__ == "__main__":
    unittest.main()
