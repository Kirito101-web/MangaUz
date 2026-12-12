"""Tests for optional OCR backend selection."""

import sys
import unittest
from unittest.mock import patch

from PIL import Image

from mangauz import ocr


class OCRBackendTests(unittest.TestCase):
    def test_auto_uses_manga_ocr_when_available_for_japanese(self):
        with patch.dict(sys.modules, {"manga_ocr": object()}):
            self.assertEqual(ocr._resolve_backend("auto", "jpn"), "manga_ocr")

    def test_auto_falls_back_to_tesseract_when_optional_package_missing(self):
        with patch.dict(sys.modules, {"manga_ocr": None}):
            self.assertEqual(ocr._resolve_backend("auto", "jpn"), "tesseract")

    def test_auto_uses_tesseract_for_non_japanese(self):
        self.assertEqual(ocr._resolve_backend("auto", "eng"), "tesseract")

    def test_unknown_backend_is_rejected(self):
        with self.assertRaises(ValueError):
            ocr._resolve_backend("unknown", "jpn")

    def test_manga_ocr_receives_rgb_image(self):
        class FakeMangaOCR:
            def __call__(self, image):
                self.image_mode = image.mode
                return "こんにちは"

        fake = FakeMangaOCR()
        with patch.object(ocr, "_get_manga_ocr", return_value=fake):
            result = ocr.extract_text_from_image(
                Image.new("L", (40, 30), 255), backend="manga_ocr"
            )
        self.assertEqual(result, "こんにちは")
        self.assertEqual(fake.image_mode, "RGB")

    def test_manga_ocr_rejects_non_japanese_language(self):
        with self.assertRaises(ValueError):
            ocr.extract_text_from_image(
                Image.new("RGB", (40, 30)), language="eng", backend="manga_ocr"
            )


if __name__ == "__main__":
    unittest.main()
