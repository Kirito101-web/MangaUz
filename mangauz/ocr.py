"""Japanese manga OCR with an optional manga-specialized backend.

Manga OCR is preferred for Japanese when installed. Tesseract remains the
lightweight fallback and supports the other configured source languages.
"""

from functools import lru_cache
from pathlib import Path

import pytesseract
from PIL import Image

from config import OCR_BACKEND, OCR_LANGUAGE, TESSERACT_CMD
from .image_processor import preprocess_image

if TESSERACT_CMD:
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD

SUPPORTED_BACKENDS = {"auto", "manga_ocr", "tesseract"}


@lru_cache(maxsize=1)
def _get_manga_ocr():
    """Load the optional model only when it is first needed."""
    try:
        from manga_ocr import MangaOcr
    except ImportError as exc:
        raise RuntimeError(
            "Manga OCR backend is not installed. Install it with "
            "'pip install -r requirements-manga-ocr.txt'."
        ) from exc
    return MangaOcr()


def _resolve_backend(backend: str, language: str) -> str:
    if backend not in SUPPORTED_BACKENDS:
        raise ValueError(f"Unknown OCR backend: {backend}")
    if backend != "auto":
        return backend
    if language == "jpn":
        try:
            import manga_ocr  # noqa: F401
        except ImportError:
            return "tesseract"
        return "manga_ocr"
    return "tesseract"


def extract_text_from_image(
    image: Image.Image,
    language: str = OCR_LANGUAGE,
    backend: str = OCR_BACKEND,
) -> str:
    """Extract text from an open image using the selected OCR backend."""
    selected = _resolve_backend(backend, language)
    if selected == "manga_ocr":
        if language != "jpn":
            raise ValueError("Manga OCR backend currently supports Japanese only")
        try:
            return _get_manga_ocr()(image.convert("RGB")).strip()
        except RuntimeError:
            raise
        except Exception as exc:
            raise RuntimeError(f"Manga OCR failed: {exc}") from exc

    try:
        prepared = preprocess_image(image)
        return pytesseract.image_to_string(
            prepared, lang=language, config="--oem 1 --psm 11"
        ).strip()
    except pytesseract.TesseractNotFoundError as exc:
        raise RuntimeError(
            "Tesseract was not found. Install it and ensure it is on PATH."
        ) from exc
    except pytesseract.TesseractError as exc:
        raise RuntimeError(
            f"Tesseract failed. Check that language data '{language}' is installed."
        ) from exc


def extract_text(
    image_path: str | Path,
    language: str = OCR_LANGUAGE,
    backend: str = OCR_BACKEND,
) -> str:
    """Extract text from a manga image file."""
    path = Path(image_path)
    if not path.is_file():
        raise FileNotFoundError(f"Image not found: {path}")

    with Image.open(path) as image:
        return extract_text_from_image(image, language=language, backend=backend)
