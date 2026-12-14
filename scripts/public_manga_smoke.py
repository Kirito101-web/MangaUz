"""Exercise the end-to-end page pipeline with a deterministic Japanese fixture.

This is an integration smoke test, not a real-manga quality benchmark. A
synthetic fixture keeps CI deterministic and makes zero-result OCR/detection
fail loudly instead of reporting a false green run.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from mangauz.bubbles import detect_speech_bubbles, render_bubble_overlay
from mangauz.cleaning import build_bubble_text_mask, inpaint_bubble_text
from mangauz.ocr import extract_text_from_image
from mangauz.translator import translate_text
from mangauz.typesetting import render_bubble_text

OUT = Path("artifacts/public-manga-smoke")
FONT_CANDIDATES = (
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
)
FIXTURE_TEXT = ("こんにちは", "元気ですか")


def _font(size: int) -> ImageFont.FreeTypeFont:
    for candidate in FONT_CANDIDATES:
        if Path(candidate).is_file():
            return ImageFont.truetype(candidate, size=size)
    raise RuntimeError("Noto CJK font missing; install fonts-noto-cjk in CI")


def create_fixture() -> Image.Image:
    """Create a clean page with two isolated speech balloons and Japanese text."""
    page = Image.new("RGB", (1600, 1000), (35, 35, 35))
    draw = ImageDraw.Draw(page)
    font = _font(76)
    balloons = ((120, 130, 740, 440), (860, 520, 1480, 830))
    for box, text in zip(balloons, FIXTURE_TEXT):
        draw.ellipse(box, fill="white", outline="black", width=12)
        bounds = draw.textbbox((0, 0), text, font=font, stroke_width=0)
        x = box[0] + (box[2] - box[0] - (bounds[2] - bounds[0])) // 2
        y = box[1] + (box[3] - box[1] - (bounds[3] - bounds[1])) // 2 - bounds[1]
        draw.text((x, y), text, font=font, fill="black")
    return page


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    page = create_fixture()
    page.save(OUT / "source.png")

    # OCR each balloon interior separately: page-level segmentation can miss sparse
    # Japanese lettering surrounded by large blank regions.
    balloon_crops = (
        page.crop((160, 170, 700, 400)),
        page.crop((900, 560, 1440, 790)),
    )
    japanese = "\\n".join(
        extract_text_from_image(crop, language="jpn", backend="tesseract")
        for crop in balloon_crops
    ).strip()
    (OUT / "ocr-ja.txt").write_text(japanese + "\n", encoding="utf-8")
    if not japanese.strip():
        raise RuntimeError("OCR returned no text for the known Japanese fixture")

    translation_status = "unavailable"
    uzbek = ""
    try:
        uzbek = translate_text(japanese, source_language="ja", target_language="uz")
        translation_status = "success" if uzbek.strip() else "empty-response"
    except RuntimeError as exc:
        translation_status = f"unavailable: {exc}"
    (OUT / "translation-uz.txt").write_text(uzbek + "\n", encoding="utf-8")

    bubbles = detect_speech_bubbles(page)
    if len(bubbles) < 2:
        raise RuntimeError(f"Expected at least 2 speech bubbles, detected {len(bubbles)}")
    render_bubble_overlay(page, bubbles).save(OUT / "bubble-overlay.png")

    cleaned = page.copy()
    mask_pixels = 0
    for bubble in bubbles:
        mask = build_bubble_text_mask(page, bubble)
        mask_pixels += int(np.count_nonzero(mask))
        cleaned = inpaint_bubble_text(cleaned, mask)
    if mask_pixels == 0 or np.array_equal(np.asarray(cleaned), np.asarray(page)):
        raise RuntimeError("Cleanup produced no changes on the known text fixture")
    cleaned.save(OUT / "cleaned-preview.png")

    # Exercise the lettering renderer independently of online translation.
    preview = render_bubble_text(
        cleaned, bubbles, {1: "Salom!", 2: "Yaxshimisan?"}, font_size=54
    )
    preview.save(OUT / "typeset-preview.png")

    report = {
        "fixture": "synthetic-japanese-speech-bubbles",
        "image_size": list(page.size),
        "ocr_backend": "tesseract",
        "ocr_characters": len(japanese),
        "ocr_nonempty": True,
        "ocr_expected_terms_found": [term for term in FIXTURE_TEXT if term in japanese],
        "translation_status": translation_status,
        "translation_characters": len(uzbek),
        "bubble_count": len(bubbles),
        "cleanup_status": "completed",
        "cleanup_mask_pixels": mask_pixels,
        "typesetting_status": "completed",
        "note": "Synthetic integration fixture only; real-page quality benchmark is separate.",
    }
    (OUT / "report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
