"""Configuration defaults for MangaUz."""

import os

TESSERACT_CMD = os.getenv("TESSERACT_CMD")
OCR_LANGUAGE = os.getenv("MANGAUZ_OCR_LANGUAGE", "jpn")
OCR_BACKEND = os.getenv("MANGAUZ_OCR_BACKEND", "auto").lower()
TARGET_LANGUAGE = os.getenv("MANGAUZ_TARGET_LANGUAGE", "uz")
