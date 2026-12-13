"""Tests for configurable translation targets."""

import unittest
from unittest.mock import patch

from mangauz.translator import translate_text


class TranslatorTests(unittest.TestCase):
    @patch("mangauz.translator.GoogleTranslator")
    def test_uses_selected_target_language(self, translator):
        translator.return_value.translate.return_value = "Salom"
        result = translate_text("こんにちは", target_language="uz")
        translator.assert_called_once_with(source="ja", target="uz")
        self.assertEqual(result, "Salom")

    @patch("mangauz.translator.GoogleTranslator")
    def test_uses_configured_target_by_default(self, translator):
        translator.return_value.translate.return_value = "Hello"
        result = translate_text("こんにちは")
        translator.assert_called_once_with(source="ja", target="uz")
        self.assertEqual(result, "Hello")

    @patch("mangauz.translator.GoogleTranslator")
    def test_empty_text_skips_translation(self, translator):
        self.assertEqual(translate_text("  ", target_language="ru"), "")
        translator.assert_not_called()


if __name__ == "__main__":
    unittest.main()
