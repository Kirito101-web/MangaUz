"""Japanese text recognition powered by Tesseract."""

from pathlib import Path

import pytesseract
from PIL import Image

from config import OCR_LANGUAGE, TESSERACT_CMD
from .image_processor import preprocess_image

if TESSERACT_CMD:
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD


def extract_text_from_image(image: Image.Image, language: str = OCR_LANGUAGE) -> str:
    """Extract text from an already-open PIL image."""
    try:
        prepared = preprocess_image(image)
        return pytesseract.image_to_string(prepared, lang=language).strip()
    except pytesseract.TesseractNotFoundError as exc:
        raise RuntimeError(
            "Tesseract was not found. Install it and ensure it is on PATH."
        ) from exc
    except pytesseract.TesseractError as exc:
        raise RuntimeError(
            f"Tesseract failed. Check that language data '{language}' is installed."
        ) from exc


def extract_text(image_path: str | Path, language: str = OCR_LANGUAGE) -> str:
    """Extract text from a manga image file using Tesseract."""
    path = Path(image_path)
    if not path.is_file():
        raise FileNotFoundError(f"Image not found: {path}")

    with Image.open(path) as image:
        return extract_text_from_image(image, language=language)
