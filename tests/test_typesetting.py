"""Tests for translated bubble text rendering."""

import unittest

import numpy as np
from PIL import Image

from mangauz.bubbles import BubbleRegion
from mangauz.typesetting import parse_bubble_text, render_bubble_text


class BubbleTypesettingTests(unittest.TestCase):
    def bubble(self):
        mask = np.zeros((100, 140), dtype=np.uint8)
        mask[15:85, 20:120] = 255
        return BubbleRegion(1, (20, 15, 120, 85), mask, mask.copy(), 7000, 0)

    def test_parse_bubble_text(self):
        self.assertEqual(parse_bubble_text("[1] Salom\n[2] Qalaysan?"), {1: "Salom", 2: "Qalaysan?"})

    def test_render_changes_only_inside_safe_mask(self):
        page = Image.new("RGB", (140, 100), "white")
        bubble = self.bubble()
        rendered = np.asarray(render_bubble_text(page, [bubble], {1: "Salom dunyo"}, font_size=18))
        source = np.asarray(page)
        outside = bubble.safe_mask == 0
        self.assertTrue(np.array_equal(rendered[outside], source[outside]))
        self.assertFalse(np.array_equal(rendered[bubble.safe_mask > 0], source[bubble.safe_mask > 0]))

    def test_empty_translation_preserves_page(self):
        page = Image.new("RGB", (140, 100), "white")
        result = render_bubble_text(page, [self.bubble()], {})
        self.assertTrue(np.array_equal(np.asarray(page), np.asarray(result)))


if __name__ == "__main__":
    unittest.main()
