"""PDF page rendering and OCR helpers."""

from io import BytesIO
from pathlib import Path

import fitz
from PIL import Image

from config import OCR_BACKEND, OCR_LANGUAGE
from .ocr import extract_text_from_image


def extract_pdf_pages(
    pdf_path: str | Path,
    start_page: int = 1,
    end_page: int | None = None,
    language: str = OCR_LANGUAGE,
    dpi: int = 220,
    backend: str = OCR_BACKEND,
) -> list[tuple[int, str]]:
    """Render a one-based PDF page range and return (page number, OCR text)."""
    path = Path(pdf_path)
    if not path.is_file():
        raise FileNotFoundError(f"PDF not found: {path}")
    if start_page < 1 or (end_page is not None and end_page < start_page):
        raise ValueError("Invalid PDF page range")
    if dpi < 72 or dpi > 600:
        raise ValueError("DPI must be between 72 and 600")

    results = []
    try:
        with fitz.open(path) as document:
            if start_page > document.page_count:
                raise ValueError(f"PDF has only {document.page_count} pages")
            final_page = min(end_page or document.page_count, document.page_count)
            for page_index in range(start_page - 1, final_page):
                page = document.load_page(page_index)
                pixmap = page.get_pixmap(dpi=dpi, alpha=False)
                image_bytes = pixmap.tobytes("png")
                with Image.open(BytesIO(image_bytes)) as image:
                    text = extract_text_from_image(
                        image, language=language, backend=backend
                    )
                results.append((page_index + 1, text))
    except fitz.FileDataError as exc:
        raise ValueError("The PDF is invalid or cannot be opened") from exc

    return results
