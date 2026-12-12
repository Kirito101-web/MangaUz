"""Unit tests for MangaUz image preprocessing, CLI parsing, and PDF rendering."""

import tempfile
import unittest
from argparse import ArgumentTypeError
from pathlib import Path
from unittest.mock import patch

import fitz
from PIL import Image

from main import parse_page_range
from mangauz.image_processor import preprocess_image
from mangauz.pdf_processor import extract_pdf_pages


class ImageProcessorTests(unittest.TestCase):
    def test_preprocess_returns_grayscale(self):
        result = preprocess_image(Image.new("RGB", (100, 80), "white"))
        self.assertEqual(result.mode, "L")

    def test_small_image_is_enlarged(self):
        result = preprocess_image(Image.new("RGB", (100, 80), "white"))
        self.assertEqual(result.size, (200, 160))


class PageRangeTests(unittest.TestCase):
    def test_valid_range(self):
        self.assertEqual(parse_page_range("2-8"), (2, 8))

    def test_invalid_range(self):
        with self.assertRaises(ArgumentTypeError):
            parse_page_range("8-2")


class PdfProcessorTests(unittest.TestCase):
    def create_pdf(self, path: Path, pages: int = 3):
        document = fitz.open()
        for index in range(pages):
            page = document.new_page()
            page.insert_text((72, 72), f"Test page {index + 1}")
        document.save(path)
        document.close()

    def test_extracts_requested_page_range(self):
        with tempfile.TemporaryDirectory() as directory:
            pdf_path = Path(directory) / "sample.pdf"
            self.create_pdf(pdf_path)
            with patch("mangauz.pdf_processor.extract_text_from_image", return_value="recognized") as mocked:
                result = extract_pdf_pages(pdf_path, start_page=2, end_page=3)
        self.assertEqual(result, [(2, "recognized"), (3, "recognized")])
        self.assertEqual(mocked.call_args.kwargs["language"], "jpn")

    def test_rejects_page_range_beyond_document(self):
        with tempfile.TemporaryDirectory() as directory:
            pdf_path = Path(directory) / "sample.pdf"
            self.create_pdf(pdf_path, pages=1)
            with self.assertRaises(ValueError):
                extract_pdf_pages(pdf_path, start_page=2)

    def test_rejects_invalid_dpi(self):
        with tempfile.TemporaryDirectory() as directory:
            pdf_path = Path(directory) / "sample.pdf"
            self.create_pdf(pdf_path, pages=1)
            with self.assertRaises(ValueError):
                extract_pdf_pages(pdf_path, dpi=50)


if __name__ == "__main__":
    unittest.main()
