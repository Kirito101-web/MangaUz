"""Basic tests for MangaUz image preprocessing."""

import unittest

from PIL import Image

from mangauz.image_processor import preprocess_image


class ImageProcessorTests(unittest.TestCase):
    def test_preprocess_returns_grayscale(self):
        result = preprocess_image(Image.new("RGB", (100, 80), "white"))
        self.assertEqual(result.mode, "L")

    def test_small_image_is_enlarged(self):
        result = preprocess_image(Image.new("RGB", (100, 80), "white"))
        self.assertEqual(result.size, (200, 160))


if __name__ == "__main__":
    unittest.main()
