"""Command-line interface for MangaUz."""

import argparse
from pathlib import Path

from mangauz.ocr import extract_text
from mangauz.translator import translate_text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Extract Japanese text from manga images and optionally translate it to Uzbek."
    )
    parser.add_argument("image", help="Path to a manga page image")
    parser.add_argument("--translate", action="store_true", help="Translate OCR text into Uzbek")
    parser.add_argument("--output", help="Save results to a UTF-8 text file")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        japanese_text = extract_text(args.image)
        if not japanese_text:
            print("No text was recognized. Try a clearer or higher-resolution image.")
            return 0

        result = f"=== Japanese OCR ===\n{japanese_text}\n"
        if args.translate:
            result += f"\n=== Uzbek translation ===\n{translate_text(japanese_text)}\n"

        if args.output:
            output_path = Path(args.output)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(result, encoding="utf-8")
            print(f"Results saved to: {output_path}")
        else:
            print(result)
        return 0
    except (FileNotFoundError, RuntimeError, ValueError) as exc:
        print(f"Error: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
