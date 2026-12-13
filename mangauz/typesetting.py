"""Conservative horizontal typesetting for translated speech bubbles."""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from mangauz.bubbles import BubbleRegion


def parse_bubble_text(text: str) -> dict[int, str]:
    """Parse lines formatted as '[bubble_id] translated text'."""
    parsed: dict[int, str] = {}
    for line in text.splitlines():
        match = re.match(r"^\s*\[(\d+)\]\s*(.*?)\s*$", line)
        if match and match.group(2):
            parsed[int(match.group(1))] = match.group(2)
    return parsed


def _font(size: int, font_path: str | None = None) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [font_path, "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            try:
                return ImageFont.truetype(candidate, size=size)
            except OSError:
                pass
    return ImageFont.load_default()


def _wrap_text(draw: ImageDraw.ImageDraw, text: str, font, max_width: int) -> list[str]:
    words = text.split()
    if not words:
        return []
    lines: list[str] = []
    current = words[0]
    for word in words[1:]:
        candidate = f"{current} {word}"
        if draw.textbbox((0, 0), candidate, font=font)[2] <= max_width:
            current = candidate
        else:
            lines.append(current)
            current = word
    lines.append(current)
    # Long unbroken words are split by characters so they remain inside the bubble.
    wrapped: list[str] = []
    for line in lines:
        chunk = ""
        for char in line:
            candidate = chunk + char
            if chunk and draw.textbbox((0, 0), candidate, font=font)[2] > max_width:
                wrapped.append(chunk)
                chunk = char
            else:
                chunk = candidate
        if chunk:
            wrapped.append(chunk)
    return wrapped


def render_bubble_text(
    image: Image.Image,
    bubbles: list[BubbleRegion],
    translations: dict[int, str],
    *,
    font_size: int = 22,
    font_path: str | None = None,
    color: tuple[int, int, int] = (20, 20, 20),
    outline: bool = True,
) -> Image.Image:
    """Render translated text centered and clipped to each bubble safe interior."""
    if not 6 <= font_size <= 96:
        raise ValueError("font_size must be between 6 and 96")
    base = image.convert("RGB").copy()
    for bubble in bubbles:
        text = translations.get(bubble.region_id, "").strip()
        if not text:
            continue
        left, top, right, bottom = bubble.bbox
        safe = bubble.safe_mask[top:bottom, left:right] > 0
        if not np.any(safe):
            continue
        ys, xs = np.where(safe)
        x0, x1 = int(xs.min()), int(xs.max()) + 1
        y0, y1 = int(ys.min()), int(ys.max()) + 1
        width, height = x1 - x0, y1 - y0
        layer = Image.new("RGBA", (right - left, bottom - top), (0, 0, 0, 0))
        draw = ImageDraw.Draw(layer)
        chosen_font = None
        chosen_lines: list[str] = []
        chosen_spacing = 2
        for size in range(font_size, 5, -1):
            candidate_font = _font(size, font_path)
            lines = _wrap_text(draw, text, candidate_font, max(1, width - 8))
            spacing = max(1, size // 6)
            boxes = [draw.textbbox((0, 0), line, font=candidate_font) for line in lines]
            total_height = sum(box[3] - box[1] for box in boxes) + spacing * max(0, len(lines) - 1)
            if total_height <= height - 8 and all(box[2] - box[0] <= width - 8 for box in boxes):
                chosen_font, chosen_lines, chosen_spacing = candidate_font, lines, spacing
                break
        if chosen_font is None:
            chosen_font = _font(6, font_path)
            chosen_lines = _wrap_text(draw, text, chosen_font, max(1, width - 4))
        boxes = [draw.textbbox((0, 0), line, font=chosen_font) for line in chosen_lines]
        total_height = sum(box[3] - box[1] for box in boxes) + chosen_spacing * max(0, len(boxes) - 1)
        y = max(y0, y0 + (height - total_height) // 2)
        for line, box in zip(chosen_lines, boxes):
            line_width = box[2] - box[0]
            x = x0 + max(0, (width - line_width) // 2)
            kwargs = {"font": chosen_font, "fill": color}
            if outline:
                kwargs.update({"stroke_width": 1, "stroke_fill": (255, 255, 255)})
            draw.text((x, y - box[1]), line, **kwargs)
            y += (box[3] - box[1]) + chosen_spacing
        # Composite only within the eroded interior; no lettering escapes the balloon.
        patch = base.crop((left, top, right, bottom)).convert("RGBA")
        patch.alpha_composite(layer)
        rendered = patch.convert("RGB")
        original = np.asarray(base).copy()
        replacement = np.asarray(rendered)
        original[top:bottom, left:right][safe] = replacement[safe]
        base = Image.fromarray(original)
    return base
