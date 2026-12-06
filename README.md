# MangaUz 🇺🇿

**Japanese manga OCR and Uzbek translation — an open-source Python project.**

MangaUz is a command-line tool that extracts Japanese text from manga page images or PDF files and can translate the recognized text into Uzbek.

## Features

- Preprocess manga images to improve OCR readability.
- Extract Japanese text with Tesseract OCR.
- Process individual image files and PDF page ranges.
- Translate recognized text into Uzbek.
- Save OCR and translation results as UTF-8 text files.

## Project status

🚧 **Work in progress — MVP**

The current version extracts text and translates it. It does not yet place translated text back into manga panels or preserve speech-bubble layout.

## Requirements

- Python 3.10+
- Tesseract OCR and Japanese language data (`jpn`)
- Python packages in `requirements.txt`

### Install system dependencies (Kali Linux / Debian / Ubuntu)

```bash
sudo apt update
sudo apt install tesseract-ocr tesseract-ocr-jpn
```

## Installation

```bash
git clone https://github.com/Kirito101-web/MangaUz.git
cd MangaUz
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

OCR a manga image:

```bash
python main.py manga-page.jpg
```

OCR and translate an image:

```bash
python main.py manga-page.jpg --translate
```

Process an entire PDF:

```bash
python main.py manga-volume.pdf --translate --output output/volume.txt
```

Process only pages 3 through 8:

```bash
python main.py manga-volume.pdf --pages 3-8 --translate --output output/pages-3-8.txt
```

## Project structure

```text
MangaUz/
├── mangauz/
│   ├── __init__.py
│   ├── image_processor.py
│   ├── ocr.py
│   ├── pdf_processor.py
│   └── translator.py
├── tests/
│   └── test_basic.py
├── config.py
├── main.py
├── requirements.txt
└── README.md
```

## Notes

- OCR quality depends on scan resolution, font, page layout, and image quality.
- PDF pages are rendered locally before OCR.
- Translation uses an online service through `deep-translator`; an internet connection is required.
- Use manga files you have permission to process. MangaUz does not download copyrighted manga.
- Review machine translations before publishing them.

## Tests

```bash
python -m unittest discover -s tests -v
```

## Contributing

Issues and pull requests are welcome. Please include reproduction steps when reporting a bug.

## License

MIT. See [LICENSE](LICENSE).
