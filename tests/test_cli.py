"""Integration tests for the MangaUz command-line workflow."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from main import main


class CliIntegrationTests(unittest.TestCase):
    def run_cli(self, *arguments):
        with patch("sys.argv", ["mangauz", *map(str, arguments)]):
            return main()

    def test_image_ocr_prints_japanese_text(self):
        with patch("main.extract_text", return_value="こんにちは"), patch("builtins.print") as output:
            result = self.run_cli("page.png")
        self.assertEqual(result, 0)
        output.assert_called_once_with("=== Page 1: Japanese OCR ===\nこんにちは\n", end="")

    def test_image_ocr_translates_when_requested(self):
        with patch("main.extract_text", return_value="こんにちは"), patch(
            "main.translate_text", return_value="Salom"
        ) as translate, patch("builtins.print") as output:
            result = self.run_cli("page.png", "--translate")
        self.assertEqual(result, 0)
        translate.assert_called_once_with("こんにちは")
        self.assertIn("Salom", output.call_args.args[0])

    def test_empty_ocr_does_not_call_translation(self):
        with patch("main.extract_text", return_value=""), patch(
            "main.translate_text"
        ) as translate, patch("builtins.print") as output:
            result = self.run_cli("page.png", "--translate")
        self.assertEqual(result, 0)
        translate.assert_not_called()
        self.assertIn("No text recognized.", output.call_args.args[0])

    def test_pdf_passes_page_range_to_processor(self):
        with patch("main.extract_pdf_pages", return_value=[(2, "二ページ")]) as extract, patch(
            "builtins.print"
        ):
            result = self.run_cli("volume.PDF", "--pages", "2-2")
        self.assertEqual(result, 0)
        extract.assert_called_once()
        self.assertEqual(extract.call_args.kwargs["start_page"], 2)
        self.assertEqual(extract.call_args.kwargs["end_page"], 2)

    def test_pages_option_is_rejected_for_images(self):
        with patch("builtins.print") as output:
            result = self.run_cli("page.jpg", "--pages", "1-2")
        self.assertEqual(result, 1)
        self.assertIn("--pages can only be used with PDF files", output.call_args.args[0])

    def test_output_file_is_utf8_and_parent_is_created(self):
        with tempfile.TemporaryDirectory() as directory:
            output_path = Path(directory) / "nested" / "result.txt"
            with patch("main.extract_text", return_value="日本語"):
                result = self.run_cli("page.png", "--output", output_path)
            self.assertEqual(result, 0)
            saved = output_path.read_text(encoding="utf-8")
            self.assertIn("日本語", saved)

    def test_missing_source_returns_error_code(self):
        with patch("main.extract_text", side_effect=FileNotFoundError("missing")), patch(
            "builtins.print"
        ) as output:
            result = self.run_cli("missing.png")
        self.assertEqual(result, 1)
        self.assertIn("Error: missing", output.call_args.args[0])

    def test_translation_failure_returns_error_code(self):
        with patch("main.extract_text", return_value="こんにちは"), patch(
            "main.translate_text", side_effect=RuntimeError("translation unavailable")
        ), patch("builtins.print") as output:
            result = self.run_cli("page.png", "--translate")
        self.assertEqual(result, 1)
        self.assertIn("translation unavailable", output.call_args.args[0])


if __name__ == "__main__":
    unittest.main()
