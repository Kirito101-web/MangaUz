"""OCR-guided text region proposals for manga pages."""
from __future__ import annotations

from dataclasses import replace
from PIL import Image
import numpy as np
import pytesseract
from pytesseract import Output

from mangauz.layout import TextRegion


def detect_ocr_regions(image: Image.Image, language: str = "jpn",
                       min_confidence: float = 15.0) -> list[TextRegion]:
    """Return word-level OCR boxes; these are proposals, not guaranteed text masks."""
    if not 0 <= min_confidence <= 100:
        raise ValueError("min_confidence must be between 0 and 100")
    rgb = np.asarray(image.convert("RGB"))
    height, width = rgb.shape[:2]
    data = pytesseract.image_to_data(
        Image.fromarray(rgb), lang=language, config="--psm 11",
        output_type=Output.DICT,
    )
    found = []
    for i, value in enumerate(data["text"]):
        if not str(value).strip():
            continue
        try:
            confidence = float(data["conf"][i])
        except (TypeError, ValueError):
            continue
        if confidence < min_confidence:
            continue
        x, y, w, h = (int(data[k][i]) for k in ("left", "top", "width", "height"))
        x0, y0, x1, y1 = max(0, x), max(0, y), min(width, x+w), min(height, y+h)
        if x1 - x0 < 2 or y1 - y0 < 3:
            continue
        polygon = ((x0,y0),(x1,y0),(x1,y1),(x0,y1))
        found.append((x0, y0, x1-x0, y1-y0, polygon))
    # Japanese manga reading direction: right-to-left, then top-to-bottom.
    found.sort(key=lambda b: (round((b[1]+b[3]/2)/max(1,height*0.035)), -b[0]))
    regions = []
    for index, (x,y,w,h,polygon) in enumerate(found):
        regions.append(TextRegion(
            region_id=index+1, bbox=(x,y,w,h), polygon=polygon,
            center=(x+w/2,y+h/2), area=w*h,
            orientation="vertical" if h > w*1.35 else "horizontal",
            reading_index=index,
        ))
    return regions
