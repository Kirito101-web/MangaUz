"""Tests for OCR-guided, artwork-conservative cleanup masks."""

import unittest

import numpy as np
from PIL import Image, ImageDraw

from mangauz.bubbles import detect_speech_bubbles
from mangauz.cleaning import build_ocr_text_mask


class OCRCleanupMaskTests(unittest.TestCase):
    def test_mask_is_limited_to_ocr_boxes_and_safe_bubble(self):
        page = Image.new("RGB", (300, 220), (40, 40, 40))
        draw = ImageDraw.Draw(page)
        draw.ellipse((30, 30, 270, 190), fill="white", outline="black", width=6)
        bubbles = detect_speech_bubbles(page)
        self.assertEqual(len(bubbles), 1)

        class Region:
            bbox = (100, 90, 40, 20)

        mask = build_ocr_text_mask(page, [Region()], bubbles, dilation=5)
        self.assertGreater(np.count_nonzero(mask), 0)
        self.assertTrue(np.all(mask <= bubbles[0].safe_mask))
        outside_box = np.ones(mask.shape, dtype=bool)
        outside_box[88:112, 98:142] = False
        self.assertEqual(np.count_nonzero(mask[outside_box]), 0)

    def test_empty_regions_produce_empty_mask(self):
        page = Image.new("RGB", (300, 220), (40, 40, 40))
        draw = ImageDraw.Draw(page)
        draw.ellipse((30, 30, 270, 190), fill="white", outline="black", width=6)
        bubbles = detect_speech_bubbles(page)
        mask = build_ocr_text_mask(page, [], bubbles)
        self.assertEqual(np.count_nonzero(mask), 0)


if __name__ == "__main__":
    unittest.main()
