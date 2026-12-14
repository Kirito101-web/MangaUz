"""Run MangaUz against a public-domain/CC0 manga-page sample in CI."""
from __future__ import annotations

import hashlib
import json
import sys
import urllib.request
from pathlib import Path

# Make the repository root importable when this file is executed as a script.
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from PIL import Image

from mangauz.bubbles import detect_speech_bubbles, render_bubble_overlay
from mangauz.cleaning import build_bubble_text_mask, inpaint_bubble_text
from mangauz.ocr import extract_text_from_image
from mangauz.translator import translate_text

SAMPLE_URL = (
    "https://upload.wikimedia.org/wikipedia/commons/6/68/"
    "Manga_page_publicdomainq.png"
)
EXPECTED_SHA1 = "2a18f6f9b501df659677689fa81410ba30c4692d"
OUT = Path("artifacts/public-manga-smoke")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    sample_path = OUT / "source.png"
    request = urllib.request.Request(
        SAMPLE_URL, headers={"User-Agent": "MangaUz-CI-smoke-test/1.0"}
    )
    with urllib.request.urlopen(request, timeout=45) as response:
        payload = response.read()
    digest = hashlib.sha1(payload).hexdigest()
    if digest != EXPECTED_SHA1:
        raise RuntimeError(f"Sample checksum mismatch: {digest}")
    sample_path.write_bytes(payload)

    with Image.open(sample_path) as source:
        page = source.convert("RGB")
    page.save(OUT / "source.png")

    # Exercise Japanese OCR via the same Tesseract backend used by the CLI.
    japanese = extract_text_from_image(page, language="jpn", backend="tesseract")
    (OUT / "ocr-ja.txt").write_text(japanese + "\n", encoding="utf-8")

    # Exercise translation separately; retain the OCR output if the public
    # translation endpoint is temporarily unavailable.
    translation_status = "skipped-empty-ocr"
    uzbek = ""
    if japanese.strip():
        try:
            uzbek = translate_text(japanese, source_language="ja", target_language="uz")
            translation_status = "success" if uzbek else "empty-response"
        except RuntimeError as exc:
            translation_status = f"unavailable: {exc}"
    (OUT / "translation-uz.txt").write_text(uzbek + "\n", encoding="utf-8")

    bubbles = detect_speech_bubbles(page)
    overlay = render_bubble_overlay(page, bubbles)
    overlay.save(OUT / "bubble-overlay.png")

    cleaned = page.copy()
    cleanup_status = "skipped-no-bubbles"
    if bubbles:
        for bubble in bubbles:
            mask = build_bubble_text_mask(page, bubble)
            cleaned = inpaint_bubble_text(cleaned, mask)
        cleanup_status = "completed"
    cleaned.save(OUT / "cleaned-preview.png")

    report = {
        "sample_url": SAMPLE_URL,
        "sample_sha1": digest,
        "image_size": list(page.size),
        "ocr_backend": "tesseract",
        "ocr_characters": len(japanese),
        "ocr_nonempty": bool(japanese.strip()),
        "translation_status": translation_status,
        "translation_characters": len(uzbek),
        "bubble_count": len(bubbles),
        "cleanup_status": cleanup_status,
        "note": "Smoke test only; visual review is required before quality claims.",
    }
    (OUT / "report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
