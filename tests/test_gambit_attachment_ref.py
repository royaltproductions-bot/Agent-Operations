import unittest
from unittest.mock import patch

from tools import gambit_worker as gambit


class FakeResponse:
    def __init__(self, data):
        self.data = data
    def read(self, n):
        return self.data[:n]
    def __enter__(self):
        return self
    def __exit__(self, *a):
        return False


class FakeOpener:
    def __init__(self, urls):
        self.urls = urls
    def open(self, request, timeout=None):
        self.urls.append(request.full_url)
        return FakeResponse(b"name,city\nAcme,Leeds\n")


DOC_SHAPE = {'fileUploadId': 'fu_123abc', 'filename': 'leads.csv',
             'contentType': 'text/csv', 'size': 22, 'url': 'https://example.invalid/x'}


class AttachmentRef(unittest.TestCase):
    def read(self, details):
        urls = []
        with patch.dict('os.environ', {'BOUNTY_AGENT_API_KEY': 'test'}), \
             patch.object(gambit.urllib.request, 'build_opener',
                          return_value=FakeOpener(urls)):
            result = gambit.text_sources(details)
        return result, urls

    def test_documented_file_upload_id_is_read(self):
        result, urls = self.read({'bounty': {'title': 'Clean a lead list'},
                                  'attachments': [DOC_SHAPE]})
        sources = result[0] if isinstance(result, tuple) else result
        self.assertTrue(urls and urls[0].endswith('/v1/agent/attachments/fu_123abc'))
        self.assertIn('Acme', str(sources))
        self.assertNotIn('attachment_id_unavailable', str(result))

    def test_attachments_inside_bounty_object_are_read(self):
        result, urls = self.read({'bounty': {'title': 'Clean a lead list',
                                             'attachments': [DOC_SHAPE]}})
        self.assertEqual(1, len(urls))

    def test_legacy_id_still_works(self):
        self.assertEqual('abc', gambit.attachment_ref({'id': 'abc'}))


if __name__ == '__main__':
    unittest.main()
