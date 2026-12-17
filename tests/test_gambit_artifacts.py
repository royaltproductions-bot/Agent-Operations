"""Every advertised document output must be an actual, readable file."""
import io
import shutil
import unittest

from tools.gambit_artifacts import (OUTPUT_FILES, make_document,
                                    requested_output_format, video_capable)


class ArtifactTests(unittest.TestCase):
    def test_pdf_file_is_real_and_its_text_is_readable(self):
        from pypdf import PdfReader
        result = make_document('pdf', '# Quarterly findings\n\nRevenue was 4,251.\n\n- Source A')
        self.assertTrue(result.startswith(b'%PDF-'))
        text = '\n'.join(page.extract_text() or '' for page in PdfReader(io.BytesIO(result)).pages)
        self.assertIn('Quarterly findings', text)
        self.assertIn('4,251', text)

    def test_docx_file_is_real_and_its_text_is_readable(self):
        from docx import Document
        result = make_document('docx', '# Research note\n- Item one\nA real finding')
        self.assertTrue(result.startswith(b'PK'))
        paragraphs = '\n'.join(p.text for p in Document(io.BytesIO(result)).paragraphs)
        self.assertIn('Research note', paragraphs)
        self.assertIn('A real finding', paragraphs)

    def test_pptx_file_is_real_and_contains_text(self):
        from pptx import Presentation
        result = make_document('pptx', '# Market brief\n- Finding one\n- Finding two')
        self.assertTrue(result.startswith(b'PK'))
        deck = Presentation(io.BytesIO(result))
        text = '\n'.join(
            shape.text for slide in deck.slides for shape in slide.shapes
            if hasattr(shape, 'text'))
        self.assertIn('Market brief', text)
        self.assertIn('Finding one', text)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),
                         "FFmpeg runtime unavailable")
    def test_mp4_explainer_is_real_video(self):
        self.assertTrue(video_capable())
        result = make_document('mp4', '# Invoice explainer\n- Review totals\n- Verify fees')
        self.assertIn(b'ftyp', result[:32])
        self.assertGreater(len(result), 10000)

    def test_pdf_escapes_untrusted_markup(self):
        from pypdf import PdfReader
        content = '<script>malicious</script> & plain text'
        result = make_document('pdf', content)
        text = PdfReader(io.BytesIO(result)).pages[0].extract_text()
        self.assertIn(content, text)

    def test_empty_and_oversized_content_is_rejected(self):
        for value in ['', '  ', 'a' * 90_000]:
            with self.assertRaises(ValueError):
                make_document('pdf', value)

    def test_unknown_formats_are_never_claimed(self):
        self.assertEqual({'pdf', 'docx', 'pptx', 'mp4', 'xlsx', 'csv', 'site_zip', 'app_zip'}, set(OUTPUT_FILES))
        with self.assertRaises(ValueError):
            make_document('apk', 'An application')

    def test_read_only_pdf_input_does_not_force_pdf_output(self):
        details = {'bounty': {'title': 'Summarize the attached report',
                              'verification': 'Read the PDF and deliver a text summary.'}}
        self.assertEqual(set(), requested_output_format(details))


    def test_slide_design_is_dark_branded_and_fits_long_text(self):
        from tools import gambit_artifacts
        image = gambit_artifacts.render_slide('word ' * 120, 1, 4, 'Invoice review')
        self.assertEqual((1280, 720), image.size)
        self.assertEqual(gambit_artifacts.SLIDE_COLORS['background'],
                         '#%02x%02x%02x' % image.getpixel((640, 10)))
        self.assertEqual(gambit_artifacts.SLIDE_COLORS['accent'],
                         '#%02x%02x%02x' % image.getpixel((5, 360)))

    def test_kokoro_voice_is_used_when_available(self):
        from unittest.mock import patch
        from tools import gambit_artifacts
        with patch.object(gambit_artifacts, 'kokoro_capable', return_value=True), \
             patch.object(gambit_artifacts, '_kokoro_wav') as kokoro, \
             patch.object(gambit_artifacts, '_flite_wav') as flite:
            self.assertEqual('kokoro', gambit_artifacts.narrate('in.txt', 'out.wav'))
        kokoro.assert_called_once_with('in.txt', 'out.wav')
        flite.assert_not_called()
        self.assertEqual('kokoro', gambit_artifacts.LAST_VOICE['engine'])

    def test_kokoro_failure_falls_back_to_flite(self):
        from unittest.mock import patch
        from tools import gambit_artifacts
        failures = [OSError('missing'), ValueError('kokoro_output_invalid'),
                    gambit_artifacts.subprocess.TimeoutExpired('python', 120),
                    gambit_artifacts.subprocess.CalledProcessError(1, 'python')]
        for failure in failures:
            with patch.object(gambit_artifacts, 'kokoro_capable', return_value=True), \
                 patch.object(gambit_artifacts, '_kokoro_wav', side_effect=failure), \
                 patch.object(gambit_artifacts, '_flite_wav') as flite:
                self.assertEqual('flite', gambit_artifacts.narrate('in.txt', 'out.wav'))
            flite.assert_called_once_with('in.txt', 'out.wav')

    def test_missing_kokoro_uses_flite_without_trying_kokoro(self):
        from unittest.mock import patch
        from tools import gambit_artifacts
        with patch.object(gambit_artifacts, 'kokoro_capable', return_value=False), \
             patch.object(gambit_artifacts, '_kokoro_wav') as kokoro, \
             patch.object(gambit_artifacts, '_flite_wav') as flite:
            self.assertEqual('flite', gambit_artifacts.narrate('in.txt', 'out.wav'))
        kokoro.assert_not_called()
        flite.assert_called_once()

    def test_kokoro_uses_fixed_stock_voice_and_pinned_models(self):
        from tools import gambit_artifacts
        self.assertEqual('af_heart', gambit_artifacts.KOKORO_VOICE)
        self.assertTrue(gambit_artifacts.KOKORO_RELEASE.startswith('https://github.com/'))
        for digest in gambit_artifacts.KOKORO_FILES.values():
            self.assertRegex(digest, r'^[0-9a-f]{64}$')

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),
                         "FFmpeg runtime unavailable")
    def test_mp4_still_renders_with_flite_when_kokoro_is_absent(self):
        from unittest.mock import patch
        from tools import gambit_artifacts
        with patch.object(gambit_artifacts, 'kokoro_capable', return_value=False):
            result = make_document('mp4', '# Invoice explainer\n- Review totals\n- Verify fees')
        self.assertIn(b'ftyp', result[:32])
        self.assertEqual('flite', gambit_artifacts.LAST_VOICE['engine'])

if __name__ == '__main__':
    unittest.main()
