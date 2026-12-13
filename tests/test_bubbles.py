"""Tests for the conservative speech-bubble proposal baseline."""

import unittest

import numpy as np
from PIL import Image, ImageDraw

from mangauz.bubbles import detect_speech_bubbles, render_bubble_overlay


class SpeechBubbleDetectionTests(unittest.TestCase):
    def make_page(self):
        image = Image.new("RGB", (500, 400), "white")
        draw = ImageDraw.Draw(image)
        draw.ellipse((70, 70, 250, 190), fill="white", outline="black", width=5)
        draw.ellipse((300, 70, 430, 190), fill="white", outline="black", width=5)
        return image

    def test_detects_closed_light_balloons(self):
        regions = detect_speech_bubbles(self.make_page())
        self.assertEqual(len(regions), 2)
        self.assertTrue(all(region.area > 0 for region in regions))
        self.assertTrue(all(region.safe_mask.shape == (400, 500) for region in regions))

    def test_bbox_is_page_relative_and_exclusive(self):
        for region in detect_speech_bubbles(self.make_page()):
            left, top, right, bottom = region.bbox
            self.assertGreaterEqual(left, 0)
            self.assertGreaterEqual(top, 0)
            self.assertLess(right, 500)
            self.assertLess(bottom, 400)
            self.assertGreater(right, left)
            self.assertGreater(bottom, top)

    def test_manga_order_is_right_to_left(self):
        regions = detect_speech_bubbles(self.make_page(), reading_order="manga")
        self.assertGreater(regions[0].bbox[0], regions[1].bbox[0])

    def test_rows_are_ordered_top_to_bottom(self):
        image = Image.new("RGB", (500, 500), "white")
        draw = ImageDraw.Draw(image)
        draw.ellipse((70, 70, 220, 180), fill="white", outline="black", width=5)
        draw.ellipse((70, 280, 220, 390), fill="white", outline="black", width=5)
        regions = detect_speech_bubbles(image)
        self.assertEqual(len(regions), 2)
        self.assertLess(regions[0].bbox[1], regions[1].bbox[1])

    def test_ltr_order_is_left_to_right(self):
        regions = detect_speech_bubbles(self.make_page(), reading_order="ltr")
        self.assertLess(regions[0].bbox[0], regions[1].bbox[0])

    def test_masks_are_uint8_and_safe_mask_is_subset(self):
        for region in detect_speech_bubbles(self.make_page()):
            self.assertEqual(region.mask.dtype, np.uint8)
            self.assertEqual(region.safe_mask.dtype, np.uint8)
            self.assertTrue(np.all(region.safe_mask <= region.mask))

    def test_overlay_preserves_original_page_dimensions(self):
        page = self.make_page()
        regions = detect_speech_bubbles(page)
        overlay = render_bubble_overlay(page, regions)
        self.assertEqual(overlay.size, page.size)
        self.assertEqual(page.getpixel((10, 10)), (255, 255, 255))

    def test_rejects_invalid_parameters(self):
        page = self.make_page()
        with self.assertRaises(ValueError):
            detect_speech_bubbles(page, min_area=0)
        with self.assertRaises(ValueError):
            detect_speech_bubbles(page, reading_order="unknown")
        with self.assertRaises(ValueError):
            detect_speech_bubbles(page, clearance=0)


if __name__ == "__main__":
    unittest.main()
