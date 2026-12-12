"""Reconstruct logical OCR lines from word-level Tesseract boxes.

The grouping is deliberately conservative: it preserves source boxes and text,
and never merges words across orientation classes.
"""
from __future__ import annotations

from dataclasses import dataclass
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
        if not 0 <= self.confidence <= 100:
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


def group_ocr_words(
    words: Iterable[OCRWord],
    *,
    horizontal_reading: Literal["ltr", "rtl"] = "rtl",
    line_gap_factor: float = 1.8,
) -> list[OCRLine]:
    """Group nearby word boxes into lines/columns while retaining word geometry.

    Horizontal words are grouped by vertical overlap; vertical words by
    horizontal overlap. Japanese manga defaults to right-to-left line order.
    """
    if horizontal_reading not in ("ltr", "rtl"):
        raise ValueError("horizontal_reading must be ltr or rtl")
    if line_gap_factor <= 0:
        raise ValueError("line_gap_factor must be positive")

    source = list(words)
    groups: list[list[OCRWord]] = []
    for orientation in ("horizontal", "vertical"):
        pending = [w for w in source if w.orientation == orientation]
        pending.sort(key=lambda w: (w.bbox[1], w.bbox[0]))
        for word in pending:
            x, y, width, height = word.bbox
            best_group = None
            best_score = 0.0
            for group in groups:
                if group[0].orientation != orientation:
                    continue
                gx = [w.bbox[0] for w in group]
                gy = [w.bbox[1] for w in group]
                gw = [w.bbox[2] for w in group]
                gh = [w.bbox[3] for w in group]
                if orientation == "horizontal":
                    overlap = _overlap_ratio(y, y + height, min(gy), max(a+b for a,b in zip(gy,gh)))
                    gap = max(0, max(min(gx[i] - (gx[i] + gw[i]) for i in range(len(gx))), 0))
                    scale = median(gh)
                else:
                    overlap = _overlap_ratio(x, x + width, min(gx), max(a+b for a,b in zip(gx,gw)))
                    scale = median(gw)
                    gap = 0
                if overlap >= 0.25 and overlap > best_score:
                    best_group, best_score = group, overlap
            if best_group is None:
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

    # Read vertical columns right-to-left; horizontal rows top-to-bottom.
    lines.sort(key=lambda line: (
        0 if line.orientation == "vertical" else 1,
        -line.bbox[0] if line.orientation == "vertical" else line.bbox[1],
        line.bbox[1] if line.orientation == "vertical" else line.bbox[0],
    ))
    return lines
