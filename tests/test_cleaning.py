"""Tests for conservative bubble text-mask cleanup."""

import unittest

import cv2
import numpy as np
from PIL import Image

from mangauz.bubbles import BubbleRegion
from mangauz.cleaning import build_bubble_text_mask, inpaint_bubble_text


class BubbleCleaningTests(unittest.TestCase):
    def make_fixture(self):
        image = np.full((120, 180, 3), 255, dtype=np.uint8)
        mask = np.zeros((120, 180), dtype=np.uint8)
        cv2.ellipse(mask, (90, 60), (65, 42), 0, 0, 360, 255, -1)
        safe = cv2.erode(mask, np.ones((9, 9), dtype=np.uint8))
        cv2.line(image, (65, 55), (115, 55), (0, 0, 0), 3)
        cv2.line(image, (72, 66), (108, 66), (0, 0, 0), 3)
        bubble = BubbleRegion(
            region_id=1,
            bbox=(25, 15, 155, 105),
            mask=mask,
            safe_mask=safe,
            area=int(np.count_nonzero(safe)),
            reading_index=0,
        )
        return Image.fromarray(image), bubble

    def test_mask_contains_dark_glyphs_and_stays_inside_safe_area(self):
        image, bubble = self.make_fixture()
        mask = build_bubble_text_mask(image, bubble)
        self.assertEqual(mask.dtype, np.uint8)
        self.assertGreater(np.count_nonzero(mask), 0)
        self.assertTrue(np.all((mask > 0) <= (bubble.safe_mask > 0)))

    def test_dilation_expands_mask_without_crossing_safe_boundary(self):
        image, bubble = self.make_fixture()
        narrow = build_bubble_text_mask(image, bubble, dilation=1)
        wide = build_bubble_text_mask(image, bubble, dilation=5)
        self.assertGreaterEqual(np.count_nonzero(wide), np.count_nonzero(narrow))
        self.assertTrue(np.all((wide > 0) <= (bubble.safe_mask > 0)))

    def test_inpaint_preserves_every_pixel_outside_mask(self):
        image, bubble = self.make_fixture()
        mask = build_bubble_text_mask(image, bubble)
        cleaned = np.asarray(inpaint_bubble_text(image, mask))
        source = np.asarray(image)
        outside = mask == 0
        self.assertTrue(np.array_equal(cleaned[outside], source[outside]))
        self.assertFalse(np.array_equal(cleaned[mask > 0], source[mask > 0]))

    def test_empty_mask_returns_unchanged_copy(self):
        image, _ = self.make_fixture()
        result = np.asarray(inpaint_bubble_text(image, np.zeros((120, 180), np.uint8)))
        self.assertTrue(np.array_equal(result, np.asarray(image)))

    def test_invalid_mask_and_parameters_are_rejected(self):
        image, bubble = self.make_fixture()
        with self.assertRaises(ValueError):
            build_bubble_text_mask(image, bubble, dilation=2)
        with self.assertRaises(ValueError):
            build_bubble_text_mask(image, bubble, threshold=300)
        with self.assertRaises(ValueError):
            inpaint_bubble_text(image, np.zeros((10, 10), np.uint8))
        with self.assertRaises(ValueError):
            inpaint_bubble_text(image, np.zeros((120, 180), np.float32))
        with self.assertRaises(ValueError):
            inpaint_bubble_text(image, np.zeros((120, 180), np.uint8), radius=0)

