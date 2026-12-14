"""PySide6 desktop interface for MangaUz.

The desktop interface connects image/PDF loading, OCR, translation, bubble
review, conservative cleanup preview and translated text rendering.
"""

from __future__ import annotations

import sys
from pathlib import Path

import fitz
import numpy as np
from PIL import Image
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFileDialog,
    QLineEdit,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSlider,
    QSpinBox,
    QSplitter,
    QStatusBar,
    QTextEdit,
    QToolBar,
    QVBoxLayout,
    QWidget,
)

from mangauz.ocr import extract_text_from_image
from mangauz.bubbles import detect_speech_bubbles, render_bubble_overlay
from mangauz.ocr_regions import detect_ocr_regions
from mangauz.layout import render_region_overlay
from mangauz.translator import translate_text
from mangauz.cleaning import build_ocr_text_mask, inpaint_bubble_text
from mangauz.typesetting import parse_bubble_text, render_bubble_text


IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}


class MangaUzWindow(QMainWindow):
    """Main manga translation workspace."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("MangaUz — Manga Translator")
        self.resize(1360, 850)
        self.setMinimumSize(1000, 650)

        self.files: list[Path] = []
        self.current_path: Path | None = None
        self.page_index = 0
        self.page_count = 1
        self.page_image: Image.Image | None = None
        self.cleaned_image: Image.Image | None = None
        self.rendered_image: Image.Image | None = None
        self.detected_regions = []
        self.detected_bubbles = []
        self._build_ui()
        self._apply_style()

    def _build_ui(self) -> None:
        toolbar = QToolBar("Main toolbar")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)

        open_action = QPushButton("＋  Open")
        open_action.clicked.connect(self.open_files)
        toolbar.addWidget(open_action)

        self.autosave_button = QPushButton("Auto-Save: ON")
        self.autosave_button.setCheckable(True)
        self.autosave_button.setChecked(True)
        self.autosave_button.clicked.connect(
            lambda checked: self.autosave_button.setText(
                "Auto-Save: ON" if checked else "Auto-Save: OFF"
            )
        )
        toolbar.addWidget(self.autosave_button)

        root = QWidget()
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(12, 10, 12, 10)
        root_layout.setSpacing(10)

        action_row = QHBoxLayout()
        for label, callback in [
            ("Detect Text", self.detect_regions),
            ("Bubbles", self.detect_bubbles),
            ("Recognize", self.recognize),
            ("Bubble OCR", self.recognize_bubbles),
            ("Translate", self.translate),
            ("Segment", self.not_implemented),
            ("Clean", self.clean_bubbles),
            ("Render", self.render_bubbles),
        ]:
            button = QPushButton(label)
            button.setMinimumHeight(36)
            button.clicked.connect(callback)
            action_row.addWidget(button)
        action_row.addStretch(1)

        self.auto_mode = QComboBox()
        self.auto_mode.addItems(["Automatic", "Manual"])
        action_row.addWidget(self.auto_mode)

        export_png = QPushButton("Export PNG")
        export_png.setMinimumHeight(36)
        export_png.clicked.connect(self.export_rendered_image)
        action_row.addWidget(export_png)

        translate_all = QPushButton("Translate All")
        translate_all.setMinimumHeight(36)
        translate_all.clicked.connect(self.translate_all)
        action_row.addWidget(translate_all)

        root_layout.addLayout(action_row)

        splitter = QSplitter(Qt.Horizontal)
        splitter.setChildrenCollapsible(False)

        # Left: imported manga files.
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_title = QLabel("PROJECT FILES")
        left_title.setObjectName("panelTitle")
        left_layout.addWidget(left_title)
        self.file_list = QListWidget()
        self.file_list.currentRowChanged.connect(self.select_file)
        left_layout.addWidget(self.file_list)
        left_panel.setMinimumWidth(170)
        left_panel.setMaximumWidth(260)
        splitter.addWidget(left_panel)

        # Center: page preview and navigation.
        center_panel = QWidget()
        center_layout = QVBoxLayout(center_panel)
        center_layout.setContentsMargins(4, 0, 4, 0)
        self.preview = QLabel("Open a manga image or PDF to begin")
        self.preview.setAlignment(Qt.AlignCenter)
        self.preview.setMinimumSize(420, 480)
        self.preview.setObjectName("preview")
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(self.preview)
        center_layout.addWidget(scroll, 1)

        page_row = QHBoxLayout()
        self.previous_button = QPushButton("◀ Previous")
        self.previous_button.clicked.connect(lambda: self.change_page(-1))
        self.page_label = QLabel("Page 0 / 0")
        self.page_label.setAlignment(Qt.AlignCenter)
        self.next_button = QPushButton("Next ▶")
        self.next_button.clicked.connect(lambda: self.change_page(1))
        page_row.addWidget(self.previous_button)
        page_row.addWidget(self.page_label, 1)
        page_row.addWidget(self.next_button)
        center_layout.addLayout(page_row)
        splitter.addWidget(center_panel)

        # Right: language, OCR, translation and typography controls.
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(4, 0, 0, 0)
        right_layout.setSpacing(8)

        right_title = QLabel("TRANSLATION")
        right_title.setObjectName("panelTitle")
        right_layout.addWidget(right_title)

        language_row = QHBoxLayout()
        self.source_language = QComboBox()
        self.source_language.addItems(["Japanese", "English", "Chinese"])
        self.target_language = QComboBox()
        self.target_language.addItems(["O‘zbek", "English", "Русский"])
        language_row.addWidget(self.source_language)
        language_row.addWidget(self.target_language)
        right_layout.addLayout(language_row)

        right_layout.addWidget(QLabel("Recognized text"))
        self.source_text = QTextEdit()
        self.source_text.setPlaceholderText("OCR natijasi shu yerda ko‘rinadi…")
        right_layout.addWidget(self.source_text, 1)

        right_layout.addWidget(QLabel("Translation"))
        self.translated_text = QTextEdit()
        self.translated_text.setPlaceholderText("Tarjima shu yerda ko‘rinadi…")
        right_layout.addWidget(self.translated_text, 1)

        font_row = QHBoxLayout()
        self.font_path_edit = QLineEdit()
        self.font_path_edit.setPlaceholderText("Font file (.ttf / .otf)")
        browse_font = QPushButton("Browse")
        browse_font.clicked.connect(self.choose_font)
        self.font_size = QSpinBox()
        self.font_size.setRange(6, 72)
        self.font_size.setValue(14)
        font_row.addWidget(self.font_path_edit, 1)
        font_row.addWidget(browse_font)
        font_row.addWidget(self.font_size)
        right_layout.addLayout(font_row)

        self.outline_button = QPushButton("Outline: ON")
        self.outline_button.setCheckable(True)
        self.outline_button.setChecked(True)
        self.outline_button.clicked.connect(
            lambda checked: self.outline_button.setText(
                "Outline: ON" if checked else "Outline: OFF"
            )
        )
        right_layout.addWidget(self.outline_button)

        right_layout.addWidget(QLabel("Inpainting brush size"))
        self.brush_size = QSlider(Qt.Horizontal)
        self.brush_size.setRange(1, 21)
        self.brush_size.setValue(5)
        right_layout.addWidget(self.brush_size)

        right_panel.setMinimumWidth(260)
        right_panel.setMaximumWidth(380)
        splitter.addWidget(right_panel)
        splitter.setSizes([190, 760, 330])
        root_layout.addWidget(splitter, 1)

        self.setCentralWidget(root)
        self.setStatusBar(QStatusBar())
        self.statusBar().showMessage("Ready — open manga files to start")

    def _apply_style(self) -> None:
        self.setStyleSheet("""
            QMainWindow, QWidget { background: #202127; color: #e7e7eb; }
            QToolBar { background: #292b33; border: 0; spacing: 8px; padding: 7px; }
            QPushButton, QComboBox, QSpinBox, QLineEdit {
                background: #343741; border: 1px solid #4a4e59;
                border-radius: 5px; padding: 7px 10px; color: #f1f1f4;
            }
            QPushButton:hover { background: #454957; }
            QPushButton:checked { background: #315b86; }
            QListWidget, QTextEdit, QScrollArea {
                background: #17191e; border: 1px solid #393c46;
                border-radius: 5px; padding: 5px;
            }
            QLabel#panelTitle { color: #9ebfe5; font-weight: bold; padding: 5px 0; }
            QLabel#preview { background: #17191e; color: #9296a2; }
            QStatusBar { background: #292b33; color: #bfc2ca; }
            QSlider::groove:horizontal { height: 5px; background: #454957; }
            QSlider::handle:horizontal { background: #8eb8e8; width: 13px; margin: -5px 0; border-radius: 6px; }
        """)

    def open_files(self) -> None:
        names, _ = QFileDialog.getOpenFileNames(
            self,
            "Open manga files",
            "",
            "Manga files (*.png *.jpg *.jpeg *.webp *.bmp *.tif *.tiff *.pdf)",
        )
        if not names:
            return
        for name in names:
            path = Path(name)
            if path.suffix.lower() == ".pdf" or path.suffix.lower() in IMAGE_EXTENSIONS:
                if path not in self.files:
                    self.files.append(path)
                    self.file_list.addItem(path.name)
        if self.file_list.count() and self.file_list.currentRow() < 0:
            self.file_list.setCurrentRow(0)

    def select_file(self, row: int) -> None:
        if row < 0 or row >= len(self.files):
            return
        self.current_path = self.files[row]
        self.page_index = 0
        if self.current_path.suffix.lower() == ".pdf":
            try:
                with fitz.open(self.current_path) as document:
                    self.page_count = document.page_count
            except Exception as exc:
                self.show_error(f"Cannot open PDF: {exc}")
                return
        else:
            self.page_count = 1
        self.load_page()

    def load_page(self) -> None:
        if self.current_path is None:
            return
        try:
            if self.current_path.suffix.lower() == ".pdf":
                with fitz.open(self.current_path) as document:
                    page = document.load_page(self.page_index)
                    pix = page.get_pixmap(dpi=150, alpha=False)
                    image = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            else:
                with Image.open(self.current_path) as opened:
                    image = opened.convert("RGB").copy()
            self.page_image = image
            self.cleaned_image = None
            self.rendered_image = None
            self.detected_regions = []
            self.detected_bubbles = []
            data = image.tobytes("raw", "RGB")
            qimage = QImage(data, image.width, image.height, image.width * 3, QImage.Format_RGB888).copy()
            pixmap = QPixmap.fromImage(qimage)
            self.preview.setPixmap(
                pixmap.scaled(self.preview.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
            )
            self.page_label.setText(f"Page {self.page_index + 1} / {self.page_count}")
            self.previous_button.setEnabled(self.page_index > 0)
            self.next_button.setEnabled(self.page_index + 1 < self.page_count)
            self.statusBar().showMessage(f"Loaded {self.current_path.name}")
        except Exception as exc:
            self.show_error(f"Could not render page: {exc}")

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if self.page_image is not None:
            if self.rendered_image is not None:
                display_image = self.rendered_image
            elif self.cleaned_image is not None:
                display_image = self.cleaned_image
            elif self.detected_bubbles:
                display_image = render_bubble_overlay(self.page_image, self.detected_bubbles)
            elif self.detected_regions:
                display_image = render_region_overlay(self.page_image, self.detected_regions)
            else:
                display_image = self.page_image
            data = display_image.tobytes("raw", "RGB")
            qimage = QImage(data, display_image.width, display_image.height,
                            display_image.width * 3, QImage.Format_RGB888).copy()
            self.preview.setPixmap(QPixmap.fromImage(qimage).scaled(
                self.preview.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation
            ))

    def change_page(self, step: int) -> None:
        target = self.page_index + step
        if 0 <= target < self.page_count:
            self.page_index = target
            self.load_page()
            self.source_text.clear()
            self.translated_text.clear()

    def detect_regions(self) -> None:
        if self.page_image is None:
            self.statusBar().showMessage("Open an image or PDF first")
            return
        language = {"Japanese": "jpn", "English": "eng", "Chinese": "chi_sim"}.get(
            self.source_language.currentText(), "jpn"
        )
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            self.detected_regions = detect_ocr_regions(self.page_image, language=language)
            self.detected_bubbles = []
            display_image = render_region_overlay(self.page_image, self.detected_regions)
            data = display_image.tobytes("raw", "RGB")
            qimage = QImage(data, display_image.width, display_image.height,
                            display_image.width * 3, QImage.Format_RGB888).copy()
            self.preview.setPixmap(QPixmap.fromImage(qimage).scaled(
                self.preview.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation
            ))
            self.statusBar().showMessage(
                f"Detected {len(self.detected_regions)} text boxes — review the proposals"
            )
        except Exception as exc:
            self.show_error(str(exc))
        finally:
            QApplication.restoreOverrideCursor()

    def detect_bubbles(self) -> None:
        """Find candidate speech balloons and show a review overlay."""
        if self.page_image is None:
            self.statusBar().showMessage("Open an image or PDF first")
            return
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            self.detected_bubbles = detect_speech_bubbles(self.page_image)
            self.detected_regions = []
            display_image = render_bubble_overlay(self.page_image, self.detected_bubbles)
            data = display_image.tobytes("raw", "RGB")
            qimage = QImage(data, display_image.width, display_image.height,
                            display_image.width * 3, QImage.Format_RGB888).copy()
            self.preview.setPixmap(QPixmap.fromImage(qimage).scaled(
                self.preview.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation
            ))
            self.statusBar().showMessage(
                f"Found {len(self.detected_bubbles)} candidate bubbles — review before editing"
            )
        except Exception as exc:
            self.show_error(str(exc))
        finally:
            QApplication.restoreOverrideCursor()

    def recognize(self) -> None:
        if self.page_image is None:
            self.statusBar().showMessage("Open an image or PDF first")
            return
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            language = {"Japanese": "jpn", "English": "eng", "Chinese": "chi_sim"}.get(
                self.source_language.currentText(), "jpn"
            )
            result = extract_text_from_image(self.page_image, language=language)
            self.source_text.setPlainText(result)
            self.statusBar().showMessage("OCR completed")
        except Exception as exc:
            self.show_error(str(exc))
        finally:
            QApplication.restoreOverrideCursor()

    def recognize_bubbles(self) -> None:
        """Run Japanese OCR separately on each reviewed speech-bubble crop."""
        if self.page_image is None:
            self.statusBar().showMessage("Open an image or PDF first")
            return
        if not self.detected_bubbles:
            self.statusBar().showMessage("Run Bubbles first, then review the candidates")
            return

        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            page = np.asarray(self.page_image.convert("RGB"))
            results = []
            for bubble in self.detected_bubbles:
                left, top, right, bottom = bubble.bbox
                crop = page[top:bottom, left:right].copy()
                safe = bubble.safe_mask[top:bottom, left:right] > 0
                if crop.size == 0 or not np.any(safe):
                    continue
                crop[~safe] = 255
                recognized = extract_text_from_image(
                    Image.fromarray(crop), language="jpn"
                ).strip()
                if recognized:
                    results.append(f"[{bubble.region_id}] {recognized}")

            self.source_text.setPlainText("\n".join(results))
            self.statusBar().showMessage(
                f"Bubble OCR completed: {len(results)} non-empty bubbles"
            )
        except Exception as exc:
            self.show_error(str(exc))
        finally:
            QApplication.restoreOverrideCursor()

    def translate(self) -> None:
        text = self.source_text.toPlainText().strip()
        if not text:
            self.statusBar().showMessage("Recognize text first or enter text manually")
            return
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            target = {"O‘zbek": "uz", "English": "en", "Русский": "ru"}.get(
                self.target_language.currentText(), "uz"
            )
            if self.detected_bubbles and all(
                line.strip().startswith("[") for line in text.splitlines() if line.strip()
            ):
                translated_lines = []
                for line in text.splitlines():
                    if not line.strip():
                        continue
                    import re
                    match = re.match(r"^\s*\[(\d+)\]\s*(.*?)\s*$", line)
                    if match:
                        translated = translate_text(match.group(2), target_language=target)
                        translated_lines.append(f"[{match.group(1)}] {translated}")
                result = "\n".join(translated_lines)
            else:
                result = translate_text(text, target_language=target)
            self.translated_text.setPlainText(result)
            self.statusBar().showMessage("Translation completed")
        except Exception as exc:
            self.show_error(str(exc))
        finally:
            QApplication.restoreOverrideCursor()

    def translate_all(self) -> None:
        if self.current_path is None:
            self.statusBar().showMessage("Open a manga file first")
            return
        if self.page_count > 1:
            QMessageBox.information(
                self, "Translate All",
                "The all-pages queue will be added in the next processing milestone. "
                "For now, use Recognize and Translate page by page."
            )
        else:
            self.recognize()
            self.translate()

    def choose_font(self) -> None:
        """Choose a font file that supports Uzbek and other required glyphs."""
        path, _ = QFileDialog.getOpenFileName(
            self, "Choose font", "", "Font files (*.ttf *.otf *.ttc)"
        )
        if path:
            self.font_path_edit.setText(path)

    def clean_bubbles(self) -> None:
        """Preview heuristic bubble cleanup without changing the original page."""
        if self.page_image is None or not self.detected_bubbles:
            self.statusBar().showMessage("Open a page and run Bubbles first")
            return
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            cleaned = self.page_image.copy()
            dilation = self.brush_size.value()
            if dilation % 2 == 0:
                dilation += 1
            language = {"Japanese": "jpn", "English": "eng", "Chinese": "chi_sim"}.get(
                self.source_language.currentText(), "jpn"
            )
            text_regions = detect_ocr_regions(cleaned, language=language)
            combined = build_ocr_text_mask(
                cleaned, text_regions, self.detected_bubbles, dilation=dilation
            )
            if not np.any(combined):
                self.statusBar().showMessage(
                    "No OCR text boxes found inside the detected balloons; page left unchanged"
                )
                return
            self.cleaned_image = inpaint_bubble_text(cleaned, combined)
            self.rendered_image = None
            self._show_page_image(self.cleaned_image)
            self.statusBar().showMessage(
                "Cleanup preview ready — heuristic mask; original file is unchanged"
            )
        except Exception as exc:
            self.show_error(str(exc))
        finally:
            QApplication.restoreOverrideCursor()

    def render_bubbles(self) -> None:
        """Typeset [bubble_id] translations into the matching safe interiors."""
        if self.page_image is None or not self.detected_bubbles:
            self.statusBar().showMessage("Open a page and run Bubbles first")
            return
        translations = parse_bubble_text(self.translated_text.toPlainText())
        if not translations:
            self.statusBar().showMessage("Translate bubble OCR first; expected [ID] text lines")
            return
        base = self.cleaned_image if self.cleaned_image is not None else self.page_image
        try:
            font_path = self.font_path_edit.text().strip() or None
            self.rendered_image = render_bubble_text(
                base,
                self.detected_bubbles,
                translations,
                font_size=self.font_size.value(),
                font_path=font_path,
                outline=self.outline_button.isChecked(),
            )
            self._show_page_image(self.rendered_image)
            self.statusBar().showMessage(
                f"Rendered text into {len(translations)} bubble(s) — export to save a copy"
            )
        except Exception as exc:
            self.show_error(str(exc))

    def export_rendered_image(self) -> None:
        image = (
            self.rendered_image
            if self.rendered_image is not None
            else self.cleaned_image
        )
        if image is None:
            self.statusBar().showMessage("Clean or render a page before exporting")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Export processed manga page", "mangauz-page.png", "PNG image (*.png)"
        )
        if path:
            try:
                image.save(path, format="PNG")
                self.statusBar().showMessage(f"Saved {path}")
            except Exception as exc:
                self.show_error(str(exc))

    def _show_page_image(self, image: Image.Image) -> None:
        data = image.convert("RGB").tobytes("raw", "RGB")
        qimage = QImage(
            data, image.width, image.height, image.width * 3, QImage.Format_RGB888
        ).copy()
        self.preview.setPixmap(QPixmap.fromImage(qimage).scaled(
            self.preview.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation
        ))

    def not_implemented(self) -> None:
        QMessageBox.information(
            self,
            "Coming next",
            "This control is part of the planned manga workflow. "
            "Its image-processing engine will be connected in the next milestone."
        )

    def show_error(self, message: str) -> None:
        QMessageBox.critical(self, "MangaUz error", message)
        self.statusBar().showMessage("An error occurred")


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("MangaUz")
    window = MangaUzWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
