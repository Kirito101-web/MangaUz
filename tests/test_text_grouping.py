import unittest

from mangauz.text_grouping import OCRWord, group_ocr_words


class OCRGroupingTests(unittest.TestCase):
    def test_groups_horizontal_words_and_reads_rtl(self):
        words = [
            OCRWord("世界", (50, 10, 30, 16), 90),
            OCRWord("こんにちは", (5, 11, 40, 15), 80),
            OCRWord("次", (5, 50, 12, 15), 95),
        ]
        lines = group_ocr_words(words)
        self.assertEqual([line.text for line in lines], ["世界 こんにちは", "次"])
        self.assertEqual(lines[0].bbox, (5, 10, 75, 16))
        self.assertEqual(round(lines[0].confidence), 85)

    def test_groups_vertical_words_top_to_bottom(self):
        words = [
            OCRWord("日", (100, 5, 12, 14), 90, "vertical"),
            OCRWord("本", (101, 30, 11, 14), 80, "vertical"),
            OCRWord("語", (60, 5, 12, 14), 85, "vertical"),
        ]
        lines = group_ocr_words(words)
        self.assertEqual([line.text for line in lines], ["日本", "語"])
        self.assertEqual(lines[0].orientation, "vertical")

    def test_distant_boxes_on_same_row_remain_separate(self):
        words = [
            OCRWord("左", (5, 10, 12, 15), 90),
            OCRWord("右", (100, 10, 12, 15), 90),
        ]
        lines = group_ocr_words(words)
        self.assertEqual(len(lines), 2)

    def test_distant_vertical_boxes_remain_separate(self):
        words = [
            OCRWord("上", (50, 5, 12, 14), 90, "vertical"),
            OCRWord("下", (50, 100, 12, 14), 90, "vertical"),
        ]
        self.assertEqual(len(group_ocr_words(words)), 2)

    def test_gap_factor_controls_grouping(self):
        words = [
            OCRWord("A", (5, 10, 10, 12), 90),
            OCRWord("B", (30, 10, 10, 12), 90),
        ]
        self.assertEqual(len(group_ocr_words(words, line_gap_factor=2.0)), 2)
        self.assertEqual(len(group_ocr_words(words, line_gap_factor=3.0)), 1)

    def test_ltr_override(self):
        words = [OCRWord("A", (50, 10, 10, 12), 90),
                 OCRWord("B", (10, 10, 10, 12), 90)]
        self.assertEqual(group_ocr_words(words, horizontal_reading="ltr")[0].text, "B A")

    def test_rejects_invalid_word_and_options(self):
        with self.assertRaises(ValueError):
            OCRWord("", (0, 0, 10, 10), 90)
        with self.assertRaises(ValueError):
            OCRWord("x", (0, 0, 10, 10), float("nan"))
        with self.assertRaises(ValueError):
            group_ocr_words([], line_gap_factor=0)
        with self.assertRaises(ValueError):
            group_ocr_words([], horizontal_reading="sideways")


if __name__ == "__main__":
    unittest.main()
