# MangaUz — Japanese Manga OCR & Uzbek Translation 🇺🇿

**Open-source manga text recognition and translation for Japanese-to-Uzbek readers.**

*Ochiq kodli manga matnini aniqlash va yapon tilidan o‘zbek tiliga tarjima qilish vositasi.*

MangaUz is a command-line tool that extracts Japanese text from manga page images or PDF files and can translate the recognized text into Uzbek.

## Features / Imkoniyatlar

- Preprocess manga images to improve OCR readability.
- Extract Japanese text with Tesseract OCR.
- Process individual image files and selected PDF page ranges.
- Translate recognized text into Uzbek.
- Save OCR and translation results as UTF-8 text files.
- Run automated tests with GitHub Actions on pushes and pull requests.

## Project status / Loyiha holati

🚧 **Work in progress — MVP**

The current version extracts text and translates it. It does not yet place translated text back into manga panels or preserve speech-bubble layout. OCR and machine translation quality vary with the scan and text layout.

## Requirements / Talablar

- Python 3.10+
- Tesseract OCR and Japanese language data (`jpn`)
- Python packages in `requirements.txt`

### Install system dependencies (Kali Linux / Debian / Ubuntu)

```bash
sudo apt update
sudo apt install tesseract-ocr tesseract-ocr-jpn
```

## Installation / O‘rnatish

```bash
git clone https://github.com/Kirito101-web/MangaUz.git
cd MangaUz
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage / Foydalanish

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

## Tests / Testlar

Run the test suite locally:

```bash
python -m unittest discover -s tests -v
```

GitHub Actions runs the same test suite for pushes to `main`, pull requests targeting `main`, and manual workflow dispatches.

## Project structure

```text
MangaUz/
├── .github/
│   └── workflows/
│       └── tests.yml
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

## Notes / Eslatmalar

- OCR quality depends on scan resolution, font, page layout, and image quality.
- PDF pages are rendered locally before OCR.
- Translation uses an online service through `deep-translator`; an internet connection is required.
- Use manga files you have permission to process. MangaUz does not download copyrighted manga.
- Review machine translations before publishing them.

## Contributing / Hissa qo‘shish

Issues and pull requests are welcome. Please include reproduction steps when reporting a bug.

## License / Litsenziya

MIT. See [LICENSE](LICENSE).
