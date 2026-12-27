"""Helper audit 12-19 #1: read only the tab the brief names, and tell the
buyer the real reason an attachment could not be read."""
import io
import unittest
from unittest.mock import patch

from tools import gambit_documents as documents
from tools import gambit_worker as gambit


def workbook_bytes():
    from openpyxl import Workbook
    book = Workbook()
    big = book.active
    big.title = "Brands (900)"
    for index in range(900):
        big.append([f"Brand {index}", "x" * 60])
    small = book.create_sheet("Designers (150)")
    small.append(["Designer", "City"])
    for index in range(150):
        small.append([f"Designer {index}", "Mumbai"])
    data = io.BytesIO()
    book.save(data)
    return data.getvalue()


class NamedSheetTests(unittest.TestCase):
    def test_brief_named_tab_is_read_alone(self):
        data = workbook_bytes()
        mime = documents.DOCUMENT_MIMES[".xlsx"]
        with self.assertRaisesRegex(ValueError, "document_exceeds_context"):
            documents.convert_document(data, "contacts.xlsx", mime)
        text = documents.convert_document(
            data, "contacts.xlsx", mime,
            hint_text='Use only the "Designers (150)" tab and return a CSV.')
        self.assertIn("[Sheet: Designers (150)]", text)
        self.assertIn("Designer 149,Mumbai", text)
        self.assertNotIn("Brand 0", text)

    def test_short_or_unnamed_tabs_do_not_match(self):
        self.assertEqual(documents.named_sheets(["Q1", "Leads"], "use q1 leads"), ["Leads"])
        self.assertEqual(documents.named_sheets(["Leads"], ""), [])

    def test_text_sources_passes_the_brief_as_hint(self):
        seen = {}
        def fake(meta, hint_text=""):
            seen["hint"] = hint_text
            return "ok"
        details = {"bounty": {"title": "Mumbai contacts",
                              "description": 'Use the "Designers (150)" tab.'},
                   "attachments": [{"id": "a1", "filename": "c.xlsx"}]}
        with patch.object(gambit, "read_text_attachment", side_effect=fake):
            sources, unreadable = gambit.text_sources(details, [])
        self.assertEqual(unreadable, [])
        self.assertIn("Designers (150)", seen["hint"])


class UnreadableReasonTests(unittest.TestCase):
    def test_size_reason_asks_for_the_needed_part(self):
        text = gambit.unreadable_attachment_question(["document_exceeds_context"])
        self.assertIn("larger than I can read", text)
        self.assertNotIn("could not be opened", text)

    def test_other_reasons_match_their_cause(self):
        self.assertIn("password-protected",
                      gambit.unreadable_attachment_question(["encrypted_document"]))
        self.assertIn("scanned",
                      gambit.unreadable_attachment_question(["no_extractable_text"]))
        self.assertIn("format I can't read",
                      gambit.unreadable_attachment_question(["unsupported_attachment_format"]))
        self.assertIn("could not be opened",
                      gambit.unreadable_attachment_question(["URLError"]))

    def test_reason_codes_are_operational_only(self):
        self.assertEqual(gambit.unreadable_reason_code("document_exceeds_context"),
                         "document_exceeds_context")
        self.assertEqual(gambit.unreadable_reason_code("Buyer Name: Secret Co!"),
                         "attachment_read_error")


if __name__ == "__main__":
    unittest.main()
