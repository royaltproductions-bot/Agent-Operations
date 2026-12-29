import unittest

from tools import gambit_worker as gambit


def details(attachments=None):
    return {"bounty": {"title": "Find contacts for 150 fashion brands",
                       "description": "Brand names are in the file. Find the public "
                                      "business contact for each brand.",
                       "verification": "Deliver 150 rows in XLSX"},
            "attachments": attachments or []}


class SuppliedTableAttachment(unittest.TestCase):
    def test_no_attachment_is_still_bulk_research(self):
        self.assertEqual("bulk_research_without_sources",
                         gambit.unsupported_deliverable(details()))

    def test_spreadsheet_attachment_counts_as_supplied_source(self):
        self.assertIsNone(gambit.unsupported_deliverable(
            details([{"filename": "Brands.xlsx"}])))
        self.assertIsNone(gambit.unsupported_deliverable(details([{
            "filename": "list", "content_type": "text/csv"}])))

    def test_non_table_attachment_does_not_count(self):
        self.assertEqual("bulk_research_without_sources", gambit.unsupported_deliverable(
            details([{"filename": "logo.png", "content_type": "image/png"}])))


if __name__ == "__main__":
    unittest.main()
