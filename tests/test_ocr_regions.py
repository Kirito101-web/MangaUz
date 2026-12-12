"""Tests for OCR-guided text region proposals."""
import unittest
from unittest.mock import patch
from PIL import Image
from mangauz.ocr_regions import detect_ocr_regions


class OCRRegionTests(unittest.TestCase):
    @patch("mangauz.ocr_regions.pytesseract.image_to_data")
    def test_returns_word_boxes_in_source_coordinates(self, mocked):
        mocked.return_value = {
            "text": ["dialog", ""], "conf": ["91", "-1"],
            "left": [20, 0], "top": [30, 0],
            "width": [80, 0], "height": [22, 0],
        }
        regions = detect_ocr_regions(Image.new("RGB", (200, 100), "white"), language="rus")
        self.assertEqual(len(regions), 1)
        self.assertEqual(regions[0].bbox, (20, 30, 80, 22))
        self.assertEqual(regions[0].orientation, "horizontal")
        self.assertEqual(regions[0].reading_index, 0)

    def test_filters_low_confidence_words(self):
        with patch("mangauz.ocr_regions.pytesseract.image_to_data", return_value={
            "text": ["noise"], "conf": ["5"], "left": [10], "top": [10],
            "width": [30], "height": [12],
        }):
            self.assertEqual(detect_ocr_regions(Image.new("RGB", (100, 100)), "rus"), [])

    def test_rejects_invalid_confidence(self):
        with self.assertRaises(ValueError):
            detect_ocr_regions(Image.new("RGB", (100, 100)), min_confidence=101)


if __name__ == "__main__":
    unittest.main()
