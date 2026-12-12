"""Tests for deterministic layout geometry helpers."""

import unittest

import numpy as np
from PIL import Image, ImageDraw

from mangauz.layout import detect_text_regions, render_region_overlay


class LayoutDetectionTests(unittest.TestCase):
    def make_page(self):
        image = Image.new("RGB", (600, 800), "white")
        draw = ImageDraw.Draw(image)
        # Two high-contrast lettering groups at distinct positions.
        for x, y in [(100, 120), (120, 120), (140, 120), (380, 420), (400, 420)]:
            draw.rectangle((x, y, x + 9, y + 18), fill="black")
        return image

    def test_detects_candidate_regions_and_keeps_polygon(self):
        regions = detect_text_regions(self.make_page())
        self.assertGreaterEqual(len(regions), 1)
        self.assertTrue(all(len(region.polygon) >= 3 for region in regions))
        self.assertTrue(all(region.bbox[2] > 0 and region.bbox[3] > 0 for region in regions))

    def test_region_coordinates_are_inside_source_image(self):
        regions = detect_text_regions(self.make_page())
        for region in regions:
            x, y, width, height = region.bbox
            self.assertGreaterEqual(x, 0)
            self.assertGreaterEqual(y, 0)
            self.assertLessEqual(x + width, 600)
            self.assertLessEqual(y + height, 800)

    def test_manga_reading_order_prefers_right_hand_region(self):
        page = self.make_page()
        manga = detect_text_regions(page, reading_order="manga")
        ltr = detect_text_regions(page, reading_order="ltr")
        if len(manga) > 1 and len(ltr) > 1:
            self.assertGreater(manga[0].center[0], manga[-1].center[0])
            self.assertLess(ltr[0].center[0], ltr[-1].center[0])

    def test_overlay_preserves_page_dimensions(self):
        page = self.make_page()
        regions = detect_text_regions(page)
        overlay = render_region_overlay(page, regions)
        self.assertEqual(overlay.size, page.size)

    def test_invalid_options_are_rejected(self):
        with self.assertRaises(ValueError):
            detect_text_regions(self.make_page(), min_area=0)
        with self.assertRaises(ValueError):
            detect_text_regions(self.make_page(), reading_order="unknown")


if __name__ == "__main__":
    unittest.main()
