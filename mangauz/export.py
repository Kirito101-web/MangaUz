"""Multi-page manga export helpers for PDF and CBZ containers."""
from __future__ import annotations

import os
import tempfile
import zipfile
from io import BytesIO
from pathlib import Path
from typing import Iterable

import fitz
from PIL import Image


def _validated_images(images: Iterable[Image.Image]) -> list[Image.Image]:
    pages = list(images)
    if not pages:
        raise ValueError("At least one page image is required")
    if any(not isinstance(page, Image.Image) for page in pages):
        raise TypeError("Every page must be a PIL Image")
    return [page.convert("RGB") for page in pages]


def _temporary_path(destination: Path) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    handle = tempfile.NamedTemporaryFile(
        prefix=f".{destination.stem}.", suffix=destination.suffix,
        dir=destination.parent, delete=False,
    )
    handle.close()
    return Path(handle.name)


def export_pdf(
    images: Iterable[Image.Image], output_path: str | Path, *, dpi: int = 150
) -> Path:
    """Write images to a PDF in input order, using each image's pixel dimensions."""
    if not 36 <= dpi <= 600:
        raise ValueError("DPI must be between 36 and 600")
    pages = _validated_images(images)
    destination = Path(output_path)
    if destination.suffix.lower() != ".pdf":
        raise ValueError("PDF output path must end in .pdf")
    temporary = _temporary_path(destination)
    document = fitz.open()
    try:
        for image in pages:
            width_pt = image.width * 72.0 / dpi
            height_pt = image.height * 72.0 / dpi
            page = document.new_page(width=width_pt, height=height_pt)
            stream = BytesIO()
            image.save(stream, format="PNG")
            page.insert_image(page.rect, stream=stream.getvalue())
        document.save(temporary, deflate=True, garbage=3)
        os.replace(temporary, destination)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise
    finally:
        document.close()
    return destination


def export_cbz(images: Iterable[Image.Image], output_path: str | Path) -> Path:
    """Write images as ordered PNG pages in a Comic Book ZIP (CBZ) archive."""
    pages = _validated_images(images)
    destination = Path(output_path)
    if destination.suffix.lower() != ".cbz":
        raise ValueError("CBZ output path must end in .cbz")
    temporary = _temporary_path(destination)
    try:
        with zipfile.ZipFile(
            temporary, mode="w", compression=zipfile.ZIP_DEFLATED
        ) as archive:
            for index, image in enumerate(pages, start=1):
                stream = BytesIO()
                image.save(stream, format="PNG")
                archive.writestr(f"page_{index:04d}.png", stream.getvalue())
        os.replace(temporary, destination)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise
    return destination
