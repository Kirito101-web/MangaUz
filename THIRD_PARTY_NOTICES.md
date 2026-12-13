# Third-party notices

## Speech-bubble geometry baseline

The conservative light-region speech-bubble proposal implementation in
mangauz/bubbles.py is adapted from:

- Project: https://github.com/igun997/manga-translator
- Original file: manga_bubbles.py
- Copyright: Copyright (c) 2026 Indra Gunanda
- License: MIT
- Original license: https://github.com/igun997/manga-translator/blob/main/LICENSE

MangaUz's implementation is modified: it retains the deterministic
light-region geometry pass and exposes page-relative masks through MangaUz's
own BubbleRegion data contract. It does not include the upstream ONNX
balloon model or the upstream OCR, translation, and CLI pipeline.

The upstream repository separately documents its balloon ONNX weights as
Apache-2.0, derived from huyvux3005/manga109-segmentation-bubble. Those
weights are not included in this change. Their license and attribution must
be retained if they are integrated later.

## Other reviewed projects

These projects were reviewed as architectural references; no source code or
model weights from them are included in this change:

- https://github.com/PSImera/manga_translate — MIT.
- https://github.com/klaus-2/koma-studio — MIT.
