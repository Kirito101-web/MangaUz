"""Classical speech-bubble proposals adapted for MangaUz.

Adapted from the MIT-licensed geometry detector in
igun997/manga-translator (Copyright (c) 2026 Indra Gunanda).
See THIRD_PARTY_NOTICES.md. This keeps the deterministic light-region pass;
learned ONNX inference is a later optional integration.
"""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np
from PIL import Image


@dataclass(frozen=True)
class BubbleRegion:
    """Speech-bubble proposal in original-page pixel coordinates.

    bbox uses (left, top, right, bottom), with right/bottom exclusive.
    Masks are full-page uint8 arrays; safe_mask leaves clearance from the
    bubble outline for later text removal and lettering.
    """

    region_id: int
    bbox: tuple[int, int, int, int]
    mask: np.ndarray
    safe_mask: np.ndarray
    area: int
    reading_index: int


def detect_speech_bubbles(
    image: Image.Image | np.ndarray,
    *,
    min_area: int | None = None,
    reading_order: str = "manga",
    light_threshold: int = 205,
    clearance: int = 9,
) -> list[BubbleRegion]:
    """Propose closed, light speech balloons using image geometry.

    This conservative baseline does not detect borderless/open balloons,
    dark balloons, narration boxes, or SFX. Results require human review.
    """
    if reading_order not in ("manga", "ltr"):
        raise ValueError("reading_order must be 'manga' or 'ltr'")
    if not 0 <= light_threshold <= 255:
        raise ValueError("light_threshold must be between 0 and 255")
    if clearance < 1:
        raise ValueError("clearance must be positive")
    if min_area is not None and min_area < 1:
        raise ValueError("min_area must be positive")

    if isinstance(image, Image.Image):
        rgb = np.asarray(image.convert("RGB"))
    else:
        array = np.asarray(image)
        if array.ndim == 2:
            rgb = cv2.cvtColor(array.astype(np.uint8), cv2.COLOR_GRAY2RGB)
        elif array.ndim == 3 and array.shape[2] == 4:
            rgb = cv2.cvtColor(array.astype(np.uint8), cv2.COLOR_RGBA2RGB)
        elif array.ndim == 3 and array.shape[2] == 3:
            rgb = array.astype(np.uint8, copy=False)
        else:
            raise ValueError("Expected grayscale, RGB or RGBA image")

    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    height, width = gray.shape
    if height < 3 or width < 3:
        return []

    light = cv2.morphologyEx(
        (gray >= light_threshold).astype(np.uint8),
        cv2.MORPH_OPEN,
        np.ones((5, 5), dtype=np.uint8),
    )
    count, labels, stats, _ = cv2.connectedComponentsWithStats(light, 8)
    area_limit = min_area if min_area is not None else max(400, gray.size // 400)
    proposals = []

    for label in range(1, count):
        x, y, w, h, component_area = (int(v) for v in stats[label])
        fill_ratio = component_area / (w * h)
        aspect = w / h
        if (
            x == 0 or y == 0 or x + w == width or y + h == height
            or component_area < area_limit or w < 20 or h < 20
            or not 0.35 <= aspect <= 3.0
            or not 0.48 <= fill_ratio <= 0.87
        ):
            continue

        component = (labels[y:y + h, x:x + w] == label).astype(np.uint8)
        contours, _ = cv2.findContours(
            component, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )
        if not contours:
            continue
        contour = max(contours, key=cv2.contourArea)
        contour_area = cv2.contourArea(contour)
        hull_area = cv2.contourArea(cv2.convexHull(contour))
        if hull_area <= 0 or contour_area / hull_area < 0.94:
            continue

        filled = np.zeros((h, w), dtype=np.uint8)
        cv2.drawContours(filled, [contour], -1, 255, cv2.FILLED)
        mask = np.zeros((height, width), dtype=np.uint8)
        mask[y:y + h, x:x + w] = filled
        safe = cv2.erode(mask, np.ones((clearance, clearance), dtype=np.uint8))
        safe_area = int(np.count_nonzero(safe))
        if safe_area == 0:
            continue
        center_x, center_y = x + w / 2, y + h / 2
        proposals.append(
            (x, y, x + w, y + h, mask, safe, safe_area, center_x, center_y)
        )

    if reading_order == "manga":
        proposals.sort(
            key=lambda item: (
                round(item[8] / max(1, height * 0.04)), -item[7]
            )
        )
    else:
        proposals.sort(
            key=lambda item: (
                round(item[8] / max(1, height * 0.04)), item[7]
            )
        )

    return [
        BubbleRegion(
            region_id=index + 1,
            bbox=(item[0], item[1], item[2], item[3]),
            mask=item[4],
            safe_mask=item[5],
            area=item[6],
            reading_index=index,
        )
        for index, item in enumerate(proposals)
    ]



def render_bubble_overlay(
    image: Image.Image,
    regions: list[BubbleRegion],
) -> Image.Image:
    """Draw review rectangles and IDs without altering the source image."""
    from PIL import ImageDraw

    overlay = image.convert("RGB").copy()
    draw = ImageDraw.Draw(overlay)
    for region in regions:
        left, top, right, bottom = region.bbox
        draw.rectangle((left, top, right - 1, bottom - 1), outline=(40, 210, 130), width=3)
        draw.text((left + 3, max(0, top - 16)), str(region.region_id), fill=(20, 120, 70))
    return overlay
