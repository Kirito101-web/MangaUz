# MangaUz 🇺🇿

**Japanese manga OCR and Uzbek translation — an open-source Python project.**

MangaUz is a command-line tool for extracting Japanese text from manga page images and optionally translating the recognized text into Uzbek.

## Features

- Preprocess manga images to improve OCR readability.
- Extract Japanese text with Tesseract OCR.
- Translate recognized text into Uzbek.
- Save OCR and translation results as UTF-8 text files.

## Project status

🚧 **Work in progress — MVP**

The first version focuses on a simple image-to-text workflow. It does not yet edit text back into manga panels or preserve speech-bubble layout.

## Requirements

- Python 3.10+
- Tesseract OCR
- Tesseract Japanese language data (`jpn`)
- Python packages in `requirements.txt`

### Install Tesseract (Kali Linux / Debian / Ubuntu)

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

Recognize Japanese text:

```bash
python main.py path/to/page.jpg
```

Recognize and translate to Uzbek:

```bash
python main.py path/to/page.jpg --translate
```

Save results:

```bash
python main.py path/to/page.jpg --translate --output output/result.txt
```

## Project structure

```text
MangaUz/
├── mangauz/
│   ├── __init__.py
│   ├── image_processor.py
│   ├── ocr.py
│   └── translator.py
├── tests/
│   └── test_basic.py
├── config.py
├── main.py
├── requirements.txt
└── README.md
```

## Notes

- OCR quality depends on image resolution, font, page layout, and image quality.
- Translation uses an online service through `deep-translator`; an internet connection is required.
- Use manga images you have permission to process. MangaUz does not download copyrighted manga.
- Review machine translations before publishing them.

## Contributing

Issues and pull requests are welcome. Please include reproduction steps when reporting a bug.

## License

MIT. See [LICENSE](LICENSE).
