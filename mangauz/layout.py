"""Geometry-first manga layout analysis.

The first layout milestone deliberately preserves detected region geometry rather
than attempting translation or repainting. It uses classical image processing as
a deterministic baseline; semantic bubble/SFX classification is a later model task.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Literal

import cv2
import numpy as np
from PIL import Image


ReadingOrder = Literal["manga", "ltr"]


@dataclass(frozen=True)
class TextRegion:
    """A candidate lettering region in original-image pixel coordinates."""

    region_id: int
    bbox: tuple[int, int, int, int]
    polygon: tuple[tuple[int, int], ...]
    center: tuple[float, float]
    area: int
    orientation: str
    reading_index: int

    def to_dict(self) -> dict:
        """Return JSON-friendly geometry without losing polygon coordinates."""
        return asdict(self)


def _as_gray(image: Image.Image | np.ndarray) -> np.ndarray:
    if isinstance(image, Image.Image):
        rgb = np.asarray(image.convert("RGB"))
        return cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    array = np.asarray(image)
    if array.ndim == 2:
        return array.astype(np.uint8, copy=False)
    if array.ndim == 3 and array.shape[2] == 4:
        return cv2.cvtColor(array, cv2.COLOR_RGBA2GRAY)
    if array.ndim == 3 and array.shape[2] == 3:
        return cv2.cvtColor(array, cv2.COLOR_RGB2GRAY)
    raise ValueError("Expected a grayscale, RGB or RGBA image")


def detect_text_regions(
    image: Image.Image | np.ndarray,
    *,
    min_area: int = 12,
    reading_order: ReadingOrder = "manga",
) -> list[TextRegion]:
    """Find candidate text clusters and retain their contours and coordinates.

    This is a geometry proposal stage, not a production-quality text detector.
    It works best on clean, high-contrast manga scans and may also select art.
    """
    if min_area < 1:
        raise ValueError("min_area must be positive")
    if reading_order not in ("manga", "ltr"):
        raise ValueError("reading_order must be 'manga' or 'ltr'")

    gray = _as_gray(image)
    height, width = gray.shape
    if height < 3 or width < 3:
        return []

    # Adaptive thresholding handles uneven paper tones better than one global cut.
    block_size = max( fifteen := 15, min( fifteen + 2 * ((min(height, width) // 80)), 51))
    if block_size % 2 == 0:
        block_size += 1
    block_size = min(block_size, min(height, width) // 2 * 2 - 1)
    if block_size < 3:
        return []
    ink = cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY_INV, block_size, 11,
    )

    # Join nearby glyphs into candidate word/line groups without forcing a
    # speech-bubble rectangle; each resulting contour is kept as a polygon.
    kx = max(3, min(19, width // 100))
    ky = max(3, min(15, height // 140))
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (kx, ky))
    grouped = cv2.morphologyEx(ink, cv2.MORPH_CLOSE, kernel)
    contours, _ = cv2.findContours(grouped, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    candidates = []
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        area = int(cv2.contourArea(contour))
        if area < min_area or w < 2 or h < 2:
            continue
        # Ignore page-sized dark frames and broad illustration regions.
        if w > width * 0.92 and h > height * 0.92:
            continue
        perimeter = cv2.arcLength(contour, True)
        epsilon = max(1.0, 0.012 * perimeter)
        polygon = cv2.approxPolyDP(contour, epsilon, True).reshape(-1, 2)
        if len(polygon) < 3:
            continue
        orientation = "vertical" if h > w * 1.35 else "horizontal"
        candidates.append({
            "bbox": (int(x), int(y), int(w), int(h)),
            "polygon": tuple((int(px), int(py)) for px, py in polygon),
            "center": (x + w / 2.0, y + h / 2.0),
            "area": area,
            "orientation": orientation,
        })

    # Manga pages are conventionally read right-to-left, then top-to-bottom.
    if reading_order == "manga":
        candidates.sort(key=lambda item: (round(item["center"][1] / max(1, height * 0.04)), -item["center"][0]))
    else:
        candidates.sort(key=lambda item: (round(item["center"][1] / max(1, height * 0.04)), item["center"][0]))

    return [
        TextRegion(region_id=i + 1, reading_index=i, **item)
        for i, item in enumerate(candidates)
    ]


def render_region_overlay(
    image: Image.Image | np.ndarray,
    regions: list[TextRegion],
) -> Image.Image:
    """Create a review overlay showing each polygon and its region number."""
    rgb = np.asarray(image.convert("RGB") if isinstance(image, Image.Image) else image).copy()
    if rgb.ndim == 2:
        rgb = cv2.cvtColor(rgb, cv2.COLOR_GRAY2RGB)
    if rgb.shape[2] == 4:
        rgb = cv2.cvtColor(rgb, cv2.COLOR_RGBA2RGB)
    overlay = rgb.copy()
    for region in regions:
        points = np.asarray(region.polygon, dtype=np.int32).reshape((-1, 1, 2))
        cv2.polylines(overlay, [points], True, (255, 70, 40), 2)
        x, y, _, _ = region.bbox
        cv2.putText(overlay, str(region.region_id), (x, max(14, y - 4)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (30, 90, 255), 1, cv2.LINE_AA)
    return Image.fromarray(overlay)
