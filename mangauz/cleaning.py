"""Conservative text-mask cleanup for approved speech-bubble regions.

This classical threshold-based baseline is intended for review on clean,
light balloons. It can also mask dark illustration details inside a bubble;
always inspect the mask before applying it to valuable artwork.
"""

from __future__ import annotations

import cv2
import numpy as np
from PIL import Image

from mangauz.bubbles import BubbleRegion


def build_bubble_text_mask(
    image: Image.Image,
    bubble: BubbleRegion,
    *,
    threshold: int = 185,
    dilation: int = 3,
) -> np.ndarray:
    """Build a full-page mask of dark pixels inside a bubble's safe interior.

    Dilation is the odd square kernel width used to include antialiased
    edges around lettering. The returned mask is uint8 (0 or 255) and is
    always clipped to the bubble's safe interior.
    """
    if not 0 <= threshold <= 255:
        raise ValueError("threshold must be between 0 and 255")
    if dilation < 1 or dilation % 2 == 0:
        raise ValueError("dilation must be a positive odd integer")

    rgb = np.asarray(image.convert("RGB"))
    if bubble.safe_mask.shape != rgb.shape[:2]:
        raise ValueError("Bubble mask dimensions must match the source image")

    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    safe = (bubble.safe_mask > 0).astype(np.uint8)
    dark = (gray <= threshold).astype(np.uint8) * 255
    mask = cv2.bitwise_and(dark, safe * 255)
    if dilation > 1:
        kernel = np.ones((dilation, dilation), dtype=np.uint8)
        mask = cv2.dilate(mask, kernel)
        mask = cv2.bitwise_and(mask, safe * 255)
    return mask


def inpaint_bubble_text(
    image: Image.Image,
    text_mask: np.ndarray,
    *,
    radius: float = 3.0,
) -> Image.Image:
    """Erase a reviewed mask with Telea inpainting, preserving all other pixels."""
    if not np.isfinite(radius) or radius <= 0:
        raise ValueError("radius must be a finite positive number")
    rgb = np.asarray(image.convert("RGB"))
    mask = np.asarray(text_mask)
    if mask.shape != rgb.shape[:2]:
        raise ValueError("Text mask dimensions must match the source image")
    if mask.dtype != np.uint8:
        raise ValueError("Text mask must use uint8 values")
    active = mask > 0
    if not np.any(active):
        return Image.fromarray(rgb.copy())

    repaired = cv2.inpaint(rgb, mask, float(radius), cv2.INPAINT_TELEA)
    result = rgb.copy()
    result[active] = repaired[active]
    return Image.fromarray(result)


def build_ocr_text_mask(
    image: Image.Image,
    regions,
    bubbles: list[BubbleRegion],
    *,
    dilation: int = 3,
) -> np.ndarray:
    """Build a conservative mask from OCR word boxes, clipped to reviewed balloons.

    Unlike thresholding every dark pixel in a balloon, this masks only pixels
    around OCR-proposed text regions. Artwork not covered by an OCR proposal is
    left untouched. The result is still a proposal and must be reviewed.
    """
    if dilation < 1 or dilation % 2 == 0:
        raise ValueError("dilation must be a positive odd integer")
    width, height = image.size
    allowed = np.zeros((height, width), dtype=np.uint8)
    for bubble in bubbles:
        if bubble.safe_mask.shape != (height, width):
            raise ValueError("Bubble mask dimensions must match the source image")
        allowed = cv2.bitwise_or(allowed, bubble.safe_mask)

    mask = np.zeros((height, width), dtype=np.uint8)
    pad = dilation // 2
    for region in regions:
        x, y, w, h = region.bbox
        x0, y0 = max(0, x - pad), max(0, y - pad)
        x1, y1 = min(width, x + w + pad), min(height, y + h + pad)
        if x1 <= x0 or y1 <= y0:
            continue
        mask[y0:y1, x0:x1] = 255

    return cv2.bitwise_and(mask, allowed)
