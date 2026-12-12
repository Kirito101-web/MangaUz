"""Command-line interface for MangaUz."""

import argparse
from pathlib import Path

from config import OCR_BACKEND
from mangauz.ocr import SUPPORTED_BACKENDS, extract_text
from mangauz.pdf_processor import extract_pdf_pages
from mangauz.translator import translate_text


def parse_page_range(value: str) -> tuple[int, int]:
    """Parse a one-based page range such as '1-5'."""
    try:
        start, end = (int(part) for part in value.split("-", maxsplit=1))
    except (ValueError, TypeError) as exc:
        raise argparse.ArgumentTypeError("Use a page range like 1-5") from exc
    if start < 1 or end < start:
        raise argparse.ArgumentTypeError("Page range must be positive and ascending")
    return start, end


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Extract Japanese text from manga images or PDFs and optionally translate it to Uzbek."
    )
    parser.add_argument("source", help="Path to a manga image or PDF file")
    parser.add_argument("--translate", action="store_true", help="Translate OCR text into Uzbek")
    parser.add_argument("--pages", type=parse_page_range, help="PDF page range, for example 1-5")
    parser.add_argument("--output", help="Save results to a UTF-8 text file")
    parser.add_argument(
        "--ocr-backend",
        choices=sorted(SUPPORTED_BACKENDS),
        default=OCR_BACKEND,
        help="OCR engine: auto prefers Manga OCR for Japanese when installed",
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    source = Path(args.source)

    try:
        if source.suffix.lower() == ".pdf":
            start, end = args.pages if args.pages else (1, None)
            page_results = extract_pdf_pages(
                source, start_page=start, end_page=end, backend=args.ocr_backend
            )
        else:
            if args.pages:
                raise ValueError("--pages can only be used with PDF files")
            page_results = [(1, extract_text(source, backend=args.ocr_backend))]

        sections = []
        for page_number, japanese_text in page_results:
            if not japanese_text:
                sections.append(f"=== Page {page_number} ===\nNo text recognized.")
                continue

            section = f"=== Page {page_number}: Japanese OCR ===\n{japanese_text}"
            if args.translate:
                section += f"\n\n=== Page {page_number}: Uzbek translation ===\n{translate_text(japanese_text)}"
            sections.append(section)

        result = "\n\n".join(sections) + "\n"
        if args.output:
            output_path = Path(args.output)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(result, encoding="utf-8")
            print(f"Results saved to: {output_path}")
        else:
            print(result, end="")
        return 0
    except (FileNotFoundError, RuntimeError, ValueError) as exc:
        print(f"Error: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
