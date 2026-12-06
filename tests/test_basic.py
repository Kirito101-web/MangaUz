"""Basic tests for MangaUz image preprocessing and CLI parsing."""

import unittest
from argparse import ArgumentTypeError

from PIL import Image

from main import parse_page_range
from mangauz.image_processor import preprocess_image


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


if __name__ == "__main__":
    unittest.main()
