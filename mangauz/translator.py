"""Japanese-to-Uzbek translation helper."""

from deep_translator import GoogleTranslator

from config import TARGET_LANGUAGE


def translate_text(
    text: str, source_language: str = "ja", target_language: str | None = None
) -> str:
    """Translate text into the configured target language using an online service."""
    cleaned = text.strip()
    if not cleaned:
        return ""
    try:
        return GoogleTranslator(
            source=source_language,
            target=target_language or TARGET_LANGUAGE,
        ).translate(cleaned)
    except Exception as exc:
        raise RuntimeError(
            "Translation failed. Check your internet connection and try again."
        ) from exc
