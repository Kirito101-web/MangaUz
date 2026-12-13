# MangaUz — Japanese Manga OCR & Uzbek Translation 🇺🇿

**Open-source manga text recognition and translation for Japanese-to-Uzbek readers.**

*Ochiq kodli manga matnini aniqlash va yapon tilidan o‘zbek tiliga tarjima qilish vositasi.*

MangaUz includes a command-line OCR tool and an early desktop workspace for loading manga images/PDFs, recognizing Japanese text and translating it into Uzbek.

## Features / Imkoniyatlar

- Preprocess manga images to improve OCR readability.
- Use manga-specialized Manga OCR for Japanese when the optional backend is installed.
- Keep Tesseract as a lightweight fallback and for other configured source languages.
- Process individual image files and selected PDF page ranges.
- Translate recognized text into Uzbek.
- Save CLI OCR and translation results as UTF-8 text files.
- Desktop interface with a project file list, manga page preview, page navigation, OCR and translation panels.
- Experimental per-bubble OCR: runs Japanese OCR on each reviewed speech-bubble crop and labels results by bubble ID.
- GUI target-language selection for Uzbek, English and Russian translation.
- Experimental classical speech-bubble proposals for closed, light balloons, with page-relative masks and a review overlay.
- Run automated tests with GitHub Actions on pushes and pull requests.

## Project status / Loyiha holati

🚧 **Work in progress — MVP**

The desktop interface is an initial UI milestone. Image/PDF loading, page preview, OCR and single-page translation are connected to the existing backend. Text-region detection, Segment and multi-page Translate All are still incomplete. Clean now offers a conservative review-based inpainting preview, Render places translated `[bubble_id]` lines inside the matching safe bubble interiors, and Export PNG saves a processed page copy. These are experimental classical baselines; inspect the result carefully. The experimental Bubbles action proposes closed, light speech balloons using classical geometry; it does not yet detect borderless/dark balloons, captions or SFX. Inpainting and placing translated text back onto the manga page are not implemented yet. Bubble OCR uses the experimental geometry detector and may miss or incorrectly crop balloons; inspect candidates before using its text. Manga OCR improves Japanese text recognition but does not provide word coordinates or solve translation placement.

## Requirements / Talablar

- Python 3.10+
- Tesseract OCR and Japanese language data (`jpn`) for the fallback backend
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

### Optional: install manga-specialized Japanese OCR

Manga OCR is an Apache-2.0 open-source project designed for vertical/horizontal Japanese manga text, furigana and varied lettering. It downloads model weights (about 400 MB) on first use and requires PyTorch/Transformers.

```bash
pip install -r requirements-manga-ocr.txt
```

The default `auto` backend uses Manga OCR for Japanese if installed; otherwise it falls back to Tesseract. Set `MANGAUZ_OCR_BACKEND=tesseract` to force Tesseract.

## Desktop application / Grafik ilova

Launch the desktop workspace:

```bash
python run_gui.py
```

Open one or more manga images or PDF files with **Open**. Select a file in the left panel, navigate PDF pages below the preview, then use **Recognize** for page OCR or **Bubble OCR** after reviewing **Bubbles** proposals. Choose the target language in the right panel before **Translate**. The first desktop version processes the selected page; the remaining workflow buttons will be connected in later milestones.

## CLI usage / Terminal orqali foydalanish

OCR a manga image (auto-select the Japanese engine):

```bash
python main.py manga-page.jpg
```

Force the Tesseract fallback:

```bash
python main.py manga-page.jpg --ocr-backend tesseract
```

OCR and translate an image:

```bash
python main.py manga-page.jpg --translate
```

Process selected PDF pages:

```bash
python main.py manga-volume.pdf --pages 3-8 --translate --output output/pages-3-8.txt
```

## Tests / Testlar

Run the test suite locally:

```bash
python -m unittest discover -s tests -v
```

GitHub Actions runs the same test suite for pushes to `main`, pull requests targeting `main`, and manual workflow dispatches.

## Notes / Eslatmalar

- Manga OCR recognizes a whole crop/bubble but does not return word bounding boxes; it complements, rather than replaces, the geometry and region-detection modules.
- OCR quality depends on scan resolution, font, page layout, and image quality. Manga OCR can hallucinate text on blank crops, so region detection and human review remain important.
- PDF pages are rendered locally before OCR.
- Translation uses an online service through `deep-translator`; an internet connection is required.
- Use manga files you have permission to process. MangaUz does not download copyrighted manga.
- Review machine translations before publishing them.

## Contributing / Hissa qo‘shish

Issues and pull requests are welcome. Please include reproduction steps when reporting a bug.

## License / Litsenziya

MIT. See [LICENSE](LICENSE).
