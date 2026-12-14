"""Round-trip tests for multi-page PDF and CBZ export."""
import tempfile
import unittest
import zipfile
from pathlib import Path
from io import BytesIO

import fitz
from PIL import Image

from mangauz.export import export_cbz, export_pdf


class MultiPageExportTests(unittest.TestCase):
    def setUp(self):
        self.pages = [
            Image.new("RGB", (120, 180), (255, 0, 0)),
            Image.new("RGB", (240, 160), (0, 255, 0)),
            Image.new("RGB", (90, 200), (0, 0, 255)),
        ]
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def test_pdf_preserves_page_count_order_and_dimensions(self):
        output = export_pdf(self.pages, self.root / "volume.pdf", dpi=72)
        with fitz.open(output) as document:
            self.assertEqual(document.page_count, 3)
            for index, image in enumerate(self.pages):
                page = document.load_page(index)
                self.assertAlmostEqual(page.rect.width, image.width, places=2)
                self.assertAlmostEqual(page.rect.height, image.height, places=2)
                pix = page.get_pixmap()
                self.assertGreater(pix.width, 0)
                self.assertGreater(pix.height, 0)

    def test_cbz_preserves_page_order_and_pixel_dimensions(self):
        output = export_cbz(self.pages, self.root / "volume.cbz")
        with zipfile.ZipFile(output) as archive:
            names = archive.namelist()
            self.assertEqual(names, [
                "page_0001.png", "page_0002.png", "page_0003.png"
            ])
            for name, expected in zip(names, self.pages):
                with Image.open(BytesIO(archive.read(name))) as actual:
                    self.assertEqual(actual.size, expected.size)
                    self.assertEqual(actual.getpixel((0, 0)), expected.getpixel((0, 0)))

    def test_empty_export_is_rejected(self):
        with self.assertRaises(ValueError):
            export_pdf([], self.root / "empty.pdf")
        with self.assertRaises(ValueError):
            export_cbz([], self.root / "empty.cbz")

    def test_wrong_extension_is_rejected(self):
        with self.assertRaises(ValueError):
            export_pdf(self.pages, self.root / "volume.cbz")
        with self.assertRaises(ValueError):
            export_cbz(self.pages, self.root / "volume.zip")

    def test_invalid_dpi_is_rejected(self):
        with self.assertRaises(ValueError):
            export_pdf(self.pages, self.root / "volume.pdf", dpi=10)


if __name__ == "__main__":
    unittest.main()
