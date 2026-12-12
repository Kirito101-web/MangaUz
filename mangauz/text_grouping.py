"""Reconstruct logical OCR lines from word-level Tesseract boxes.

Grouping preserves each source box and avoids joining distant text that merely
shares a row or column. It is a geometric proposal, not semantic bubble parsing.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from statistics import median
from typing import Iterable, Literal


Orientation = Literal["horizontal", "vertical"]


@dataclass(frozen=True)
class OCRWord:
    text: str
    bbox: tuple[int, int, int, int]
    confidence: float
    orientation: Orientation = "horizontal"

    def __post_init__(self) -> None:
        x, y, width, height = self.bbox
        if not self.text.strip():
            raise ValueError("OCR word text must not be empty")
        if x < 0 or y < 0 or width < 1 or height < 1:
            raise ValueError("OCR word bbox must have non-negative origin and positive size")
        if not isfinite(self.confidence) or not 0 <= self.confidence <= 100:
            raise ValueError("OCR confidence must be between 0 and 100")
        if self.orientation not in ("horizontal", "vertical"):
            raise ValueError("orientation must be horizontal or vertical")


@dataclass(frozen=True)
class OCRLine:
    text: str
    bbox: tuple[int, int, int, int]
    confidence: float
    orientation: Orientation
    words: tuple[OCRWord, ...]


def _overlap_ratio(a0: int, a1: int, b0: int, b1: int) -> float:
    overlap = max(0, min(a1, b1) - max(a0, b0))
    return overlap / max(1, min(a1 - a0, b1 - b0))


def _interval_gap(a0: int, a1: int, b0: int, b1: int) -> int:
    """Distance between two intervals; zero when they overlap."""
    return max(0, max(a0, b0) - min(a1, b1))


def _can_join(word: OCRWord, group: list[OCRWord], gap_factor: float) -> float:
    """Return alignment score when a word belongs to a nearby line/column."""
    x, y, width, height = word.bbox
    gx0 = min(w.bbox[0] for w in group)
    gy0 = min(w.bbox[1] for w in group)
    gx1 = max(w.bbox[0] + w.bbox[2] for w in group)
    gy1 = max(w.bbox[1] + w.bbox[3] for w in group)

    if word.orientation == "horizontal":
        overlap = _overlap_ratio(y, y + height, gy0, gy1)
        typical_height = median(w.bbox[3] for w in group)
        gap = _interval_gap(x, x + width, gx0, gx1)
        scale = typical_height
    else:
        overlap = _overlap_ratio(x, x + width, gx0, gx1)
        typical_width = median(w.bbox[2] for w in group)
        gap = _interval_gap(y, y + height, gy0, gy1)
        scale = typical_width

    if overlap < 0.25 or gap > scale * gap_factor:
        return 0.0
    return overlap


def group_ocr_words(
    words: Iterable[OCRWord],
    *,
    horizontal_reading: Literal["ltr", "rtl"] = "rtl",
    line_gap_factor: float = 1.8,
) -> list[OCRLine]:
    """Group nearby OCR boxes, preserving geometry and manga reading order.

    Horizontal words are joined only when their vertical spans align and the
    horizontal gap is bounded by a multiple of the median glyph height.
    Vertical glyphs use the corresponding horizontal alignment and vertical
    gap rule. Japanese manga defaults to right-to-left ordering.
    """
    if horizontal_reading not in ("ltr", "rtl"):
        raise ValueError("horizontal_reading must be ltr or rtl")
    if not isfinite(line_gap_factor) or line_gap_factor <= 0:
        raise ValueError("line_gap_factor must be a finite positive number")

    source = list(words)
    groups: list[list[OCRWord]] = []
    for orientation in ("horizontal", "vertical"):
        pending = [w for w in source if w.orientation == orientation]
        pending.sort(key=lambda w: (w.bbox[1], w.bbox[0]))
        for word in pending:
            candidates = [
                (_can_join(word, group, line_gap_factor), group)
                for group in groups
                if group[0].orientation == orientation
            ]
            score, best_group = max(candidates, key=lambda item: item[0], default=(0.0, None))
            if best_group is None or score == 0:
                groups.append([word])
            else:
                best_group.append(word)

    lines: list[OCRLine] = []
    for group in groups:
        orientation = group[0].orientation
        if orientation == "horizontal":
            group.sort(key=lambda w: w.bbox[0], reverse=horizontal_reading == "rtl")
        else:
            group.sort(key=lambda w: w.bbox[1])
        x0 = min(w.bbox[0] for w in group)
        y0 = min(w.bbox[1] for w in group)
        x1 = max(w.bbox[0] + w.bbox[2] for w in group)
        y1 = max(w.bbox[1] + w.bbox[3] for w in group)
        separator = "" if orientation == "vertical" else " "
        lines.append(OCRLine(
            text=separator.join(w.text for w in group),
            bbox=(x0, y0, x1 - x0, y1 - y0),
            confidence=sum(w.confidence for w in group) / len(group),
            orientation=orientation,
            words=tuple(group),
        ))

    lines.sort(key=lambda line: (
        0 if line.orientation == "vertical" else 1,
        -line.bbox[0] if line.orientation == "vertical" else line.bbox[1],
        line.bbox[1] if line.orientation == "vertical" else line.bbox[0],
    ))
    return lines
