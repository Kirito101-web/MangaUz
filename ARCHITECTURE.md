# MangaUz — Architecture and data contracts

## 1. Architectural principles

1. **Non-destructive by default:** source page pixels are immutable; all cleanup and lettering are stored as layers/masks.
2. **Geometry is first-class:** every region uses original-page pixel coordinates and an explicit coordinate-space identifier.
3. **Human-in-the-loop:** detections and translations are proposals until accepted or edited.
4. **Replaceable engines:** OCR, detection, translation and inpainting are behind interfaces; provider-specific code does not leak into the GUI.
5. **Reproducible projects:** save source identity, configuration, engine versions and user edits.
6. **Observable pipeline:** each stage reports status, confidence, warnings, timing and errors.
7. **Offline-aware:** local operations remain available without a network; online translation clearly signals network dependency.

## 2. Proposed package layout

```text
mangauz/
  core/
    models.py          # Project, Page, Region, TextBlock, Translation, Style
    schema.py          # Serialization and schema migrations
    coordinates.py     # Coordinate transforms and validation
    pipeline.py        # Stage orchestration and cancellation contracts
    events.py          # Progress and diagnostic events
  io/
    importers.py       # Image, PDF, CBZ import
    exporters.py       # Image, PDF, CBZ export
    project_store.py   # Project persistence
  imaging/
    preprocess.py
    masks.py
    compositing.py
  detection/
    panels.py
    bubbles.py
    text_regions.py
    reading_order.py
  ocr/
    base.py
    tesseract.py
    grouping.py
  analysis/
    classification.py
    associations.py
    glossary.py
  translation/
    base.py
    providers/
    memory.py
  cleaning/
    base.py
    inpainting.py
  typesetting/
    layout.py
    fonts.py
    renderer.py
  gui/
    main_window.py
    canvas/
    panels/
  cli/
    main.py
tests/
  unit/
  integration/
  fixtures/
  benchmarks/
docs/
```

The existing repository modules should be migrated incrementally; do not rename everything in one risky change. Keep compatibility wrappers while callers are moved and tests are added.

## 3. Core data contract (conceptual v1)

A project contains pages. Each page references an immutable source asset and has editable region records. Region geometry is always stored in source-image pixels, with origin at top-left, x increasing right and y increasing down.

A region record should contain:
- stable UUID, page ID and schema version;
- type proposal and human-confirmed type separately;
- bbox `[x, y, width, height]` and polygon points;
- coordinate-space/source dimensions;
- orientation and reading-order index;
- source text, corrected text and translated text separately;
- OCR confidence and engine provenance;
- optional bubble/panel association;
- typography/style settings;
- cleanup mask/layer reference;
- per-stage status, warnings and edit history.

Never overwrite the Japanese source text with a translation. Never infer confidence from a missing value. Never treat OCR word boxes as speech-bubble polygons.

## 4. Pipeline contracts

Each stage accepts typed input and returns typed output plus diagnostics. A stage must:
- validate input dimensions and coordinate space;
- preserve source assets;
- report skipped/failed regions explicitly;
- support cancellation for long jobs;
- avoid global mutable configuration;
- be deterministic when using deterministic algorithms;
- record model/provider versions and parameters.

Suggested states: `pending`, `running`, `needs_review`, `succeeded`, `failed`, `skipped`, `cancelled`.

## 5. Engine boundaries

- Detection proposes geometry; it does not edit pixels.
- OCR reads text; it does not decide final translation or paint the page.
- Analysis groups and labels OCR results; it does not silently change source text.
- Translation returns candidate text and metadata; it does not typeset.
- Cleaning consumes approved masks and emits a reversible layer.
- Typesetting consumes approved translation and region geometry, emitting editable vector/raster layers.
- Renderer composites layers and exports; it does not mutate source assets.
- GUI coordinates user edits and displays diagnostics; it does not own business logic.

## 6. Error and configuration policy

Use typed, actionable errors at module boundaries. Keep user-facing messages concise and logs detailed. Configuration precedence should be: explicit project setting → explicit CLI/GUI setting → environment variable → documented default. Do not read environment variables at import time where it makes tests or per-project configuration impossible.

## 7. Performance policy

- Avoid loading every page of a large volume at full resolution simultaneously.
- Use thumbnails for navigation and full-resolution tiles for editing.
- Cache derived artifacts by source hash + settings + engine version.
- Keep CPU-heavy work off the GUI thread.
- Make memory limits and DPI explicit; avoid silent quality-reducing downscales.

## 8. Security and privacy

- Do not log API keys or private translation content unnecessarily.
- External providers must be opt-in and disclose data sent off-device.
- Treat imported files as untrusted; enforce size and format limits.
- Do not execute macros/scripts from manga archives or project files.
