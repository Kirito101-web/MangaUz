# MangaUz — Japanese Manga OCR & Uzbek Translation 🇺🇿

**Open-source manga text recognition and translation for Japanese-to-Uzbek readers.**

*Ochiq kodli manga matnini aniqlash va yapon tilidan o‘zbek tiliga tarjima qilish vositasi.*

MangaUz includes a command-line OCR tool and an early desktop workspace for loading manga images/PDFs, recognizing Japanese text and translating it into Uzbek.

## Features / Imkoniyatlar

- Preprocess manga images to improve OCR readability.
- Extract Japanese text with Tesseract OCR.
- Process individual image files and selected PDF page ranges.
- Translate recognized text into Uzbek.
- Save CLI OCR and translation results as UTF-8 text files.
- Desktop interface with a project file list, manga page preview, page navigation, OCR and translation panels.
- Run automated tests with GitHub Actions on pushes and pull requests.

## Project status / Loyiha holati

🚧 **Work in progress — MVP**

The desktop interface is an initial UI milestone. Image/PDF loading, page preview, OCR and single-page translation are connected to the existing backend. Detect, Segment, Clean, Render and multi-page Translate All controls are currently placeholders; speech-bubble detection, inpainting and placing translated text back onto the manga page are not implemented yet. OCR and machine translation quality vary with the scan and text layout.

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

## Desktop application / Grafik ilova

Launch the desktop workspace:

```bash
python run_gui.py
```

Open one or more manga images or PDF files with **Open**. Select a file in the left panel, navigate PDF pages below the preview, then use **Recognize** and **Translate**. The first desktop version processes the selected page; the remaining workflow buttons will be connected in later milestones.

## CLI usage / Terminal orqali foydalanish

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
│   ├── gui.py
│   ├── image_processor.py
│   ├── ocr.py
│   ├── pdf_processor.py
│   └── translator.py
├── tests/
├── config.py
├── main.py
├── run_gui.py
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
