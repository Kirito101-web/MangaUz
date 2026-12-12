# MangaUz — 10-stage delivery roadmap

**Product goal:** a desktop manga localization studio that translates Japanese manga into Uzbek while preserving original artwork, panel composition, lettering geometry, reading order, and visual style as closely as possible.

**Primary quality priority:** visual fidelity and editable layout. Translation fluency is important, but must never silently destroy the page composition.

## Delivery rules

- A stage is complete only when its acceptance criteria, automated tests, real-page checks, and documented limitations are satisfied.
- A feature existing in the UI is not evidence that its engine works.
- A mocked unit test is not a real OCR or visual-quality benchmark.
- Every page operation must preserve the original image and keep edits reversible.
- Each processing stage must expose intermediate results for human review.
- No PR is merged into `main` without the repository owner's explicit approval.
- Do not claim completion when external services, model weights, platform-specific GUI behavior, or representative source pages have not been tested.

## Stage 1 — Product foundation and architecture

**Deliverables**
- Stable package/module boundaries and shared data contracts.
- Project/page/region/document models with schema versioning.
- Reproducible setup, configuration, logging, error handling and test conventions.
- Architecture, roadmap, task register and quality gates.

**Acceptance**
- Fresh environment installation is documented and repeatable.
- Core models serialize/deserialize without losing coordinates or metadata.
- Configuration is centralized; secrets are never committed.
- CI runs on supported Python versions and reports actionable failures.

## Stage 2 — Import, page management and image preparation

**Deliverables**
- Import PNG/JPEG/WEBP/TIFF and PDF; add CBZ when ZIP handling is validated.
- Page extraction, rotation/orientation metadata, DPI handling and color mode normalization.
- Non-destructive preprocessing with original-resolution source retained.
- Page cache and memory-aware loading for long volumes.

**Acceptance**
- Multi-page PDF import/export round trips preserve page order and dimensions within defined tolerances.
- Large images fail gracefully or use bounded-memory processing.
- Original source pixels remain available for reset and comparison.
- Tests cover malformed files, corrupt pages, unusual dimensions, grayscale, RGB and RGBA.

## Stage 3 — Layout and region detection

**Deliverables**
- Separate panel, speech-bubble, text-region and SFX proposals.
- Polygon masks plus bounding boxes in original-image coordinates.
- Japanese right-to-left / vertical reading order with per-page manual correction.
- Confidence and provenance for each proposal; overlay and editable review.

**Acceptance**
- Annotated benchmark pages include clean scans, screentones, overlapping art, vertical/horizontal text, SFX and borderless panels.
- Report precision, recall and IoU per region type; do not use a single unqualified accuracy number.
- No destructive action is triggered by low-confidence proposals.
- Detection can be corrected manually and saved.

## Stage 4 — OCR and text reconstruction

**Deliverables**
- Japanese vertical and horizontal OCR, including mixed Kanji/Kana and punctuation.
- Word/line grouping into logical dialogue blocks.
- Text, confidence, orientation, line breaks, coordinates and OCR engine metadata.
- Editable OCR results and alternative OCR engine interface.

**Acceptance**
- Character error rate (CER) and word/line accuracy measured on a held-out, permission-cleared Japanese manga set.
- Vertical text, furigana, small text and stylized SFX reported separately.
- OCR output retains geometry and reading order.
- Low-confidence output is flagged for review, not silently accepted.

## Stage 5 — Semantic text analysis and dialogue management

**Deliverables**
- Classify dialogue, narration, thought, caption, sign, UI text and SFX.
- Associate text with bubbles/panels and reading order.
- Character/speaker and terminology glossary support.
- Preserve source text, corrections and provenance.

**Acceptance**
- Human-reviewed labels on representative pages; report per-class precision/recall.
- Ambiguous associations remain explicitly unresolved.
- Glossary and speaker metadata survive project save/reopen.

## Stage 6 — Translation engine (Japanese → Uzbek)

**Deliverables**
- Provider-independent translation interface; local and online provider adapters.
- Context-aware translation by page/chapter with glossary, names and honorific policy.
- Dialogue-level editing, alternative translations and translation memory.
- Network failure handling, rate limits, caching and privacy controls.

**Acceptance**
- Translation is never run on empty/invalid text or silently substituted after an error.
- Human evaluation rubric covers meaning, natural Uzbek, character voice, names and consistency.
- Provider/model/version and glossary version are recorded.
- Offline mode behavior is explicit and tested.

## Stage 7 — Cleaning and inpainting

**Deliverables**
- Editable text masks separated from bubble boundaries and artwork.
- Conservative cleanup strategies for white bubbles, flat backgrounds, screentones and complex art.
- Before/after comparison, brush repair and undo/redo.
- Non-destructive layer/mask storage.

**Acceptance**
- Original artwork can always be restored.
- Bubble outlines, panel borders, faces, hands and important line art are protected.
- Benchmark compares cleaned regions against human-reviewed references.
- High-risk masks require manual confirmation; no silent page-wide repainting.

## Stage 8 — Typesetting and lettering fidelity

**Deliverables**
- Per-region font family, size, weight, stroke, fill, alignment, line spacing and rotation.
- Auto-fit with line-break optimization and bubble/polygon containment.
- Vertical and horizontal Uzbek lettering support where appropriate.
- SFX lettering tools and manual transform controls.

**Acceptance**
- Rendered glyphs remain inside editable region masks and do not overlap protected art.
- Font fallback and missing glyphs are detected.
- Original lettering geometry and style are preserved as closely as possible.
- Visual review checks clipping, spacing, contrast, line breaks and readability.

## Stage 9 — Desktop workflow, project persistence and export

**Deliverables**
- PySide6 editor with page navigator, layers, region list, source/translation panels and comparison modes.
- Working end-to-end queue for one page and whole volume with progress, cancel and retry.
- Save/reopen project without losing masks, translations or typography.
- Export PNG/JPEG, PDF and CBZ; preserve originals and metadata where supported.

**Acceptance**
- No placeholder buttons in a release build.
- Long jobs do not freeze the UI; cancellation is safe.
- Save/reopen and export/import regression tests pass.
- Exported page count, order, dimensions and image quality are verified.

## Stage 10 — Quality assurance, packaging and release

**Deliverables**
- Automated unit, integration, regression, GUI smoke and end-to-end tests.
- Golden-page visual benchmark set with permission/usage records.
- Performance, memory, dependency and security checks.
- Linux and Windows packaging, install/uninstall instructions, user guide and release notes.

**Acceptance**
- CI is green on supported platforms and Python versions.
- No known data-loss, source-overwrite or blocking crash defects.
- Quality report publishes measured OCR, detection, translation review, layout and export results.
- Known limitations and minimum hardware are documented.
- Release is tagged only after the owner approves the release candidate.

## Current status snapshot

This roadmap is the target plan, not a claim that the ten stages are implemented. The repository currently has an MVP CLI, a preliminary PySide6 GUI, an OpenCV geometry proposal baseline and a Tesseract OCR-box proposal. Bubble/panel semantic detection, robust OCR grouping, inpainting, typesetting, full-volume processing and release-grade validation remain incomplete.

## Stage completion record

For each stage, update `docs/QUALITY_GATES.md` with commit, test command, CI run, benchmark dataset/version, measured results, reviewer and remaining limitations. Mark a stage complete only when every required gate is satisfied.
