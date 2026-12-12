# MangaUz — Engineering task register

Tasks are sequenced by dependency. Keep this list synchronized with GitHub Issues. A task is not done merely because code was committed.

## P0 — Stabilize current baseline
- [ ] Inspect and reconcile PRs #2, #3 and #4; avoid duplicate or missing changes.
- [ ] Make CI install all required dependencies and test the same branch contents that the GUI imports.
- [ ] Add CLI integration tests (including image, PDF, output file, page range, invalid input and mocked translation).
- [ ] Fix PDF OCR language default so it uses the configured language consistently.
- [ ] Remove placeholder controls or clearly disable them until real engines exist.
- [ ] Add GUI import/preview/detection smoke tests where headless CI permits.
- [ ] Verify install and launch on Linux; add Windows validation.

## Stage 1 — Foundation
- [ ] Define typed Project/Page/Region/TextBlock/Translation/Style models.
- [ ] Define schema versioning, serialization and migrations.
- [ ] Define typed pipeline result, diagnostics, progress and cancellation.
- [ ] Centralize configuration and logging.

## Stage 2 — Import and preprocessing
- [ ] Image importer validation and EXIF orientation.
- [ ] PDF page rendering with explicit DPI and language configuration.
- [ ] CBZ importer with safe archive handling.
- [ ] Non-destructive preprocessing variants and cache.
- [ ] Large-volume memory and malformed-file tests.

## Stage 3 — Detection
- [ ] Annotate a permitted representative benchmark set.
- [ ] Separate panel, bubble, text and SFX detection interfaces.
- [ ] Replace broad contour baseline with evaluated detectors.
- [ ] Merge word boxes into line/dialogue groups.
- [ ] Reading order for vertical Japanese and multi-panel pages.
- [ ] Region editing and correction persistence.

## Stage 4 — OCR
- [ ] OCR engine interface and Tesseract adapter.
- [ ] Japanese vertical/horizontal OCR evaluation.
- [ ] Furigana and SFX-specific strategy.
- [ ] OCR grouping, confidence calibration and corrections.
- [ ] CER benchmark and regression fixtures.

## Stage 5 — Analysis
- [ ] Text class schema and classifier.
- [ ] Bubble/panel association.
- [ ] Speaker/character glossary.
- [ ] Ambiguity and human-review workflow.

## Stage 6 — Translation
- [ ] Provider interface and offline/online capability declaration.
- [ ] Japanese-to-Uzbek context-aware translation.
- [ ] Glossary and translation memory.
- [ ] Provider privacy disclosure, caching and retry/rate-limit policy.
- [ ] Human evaluation set and consistency review.

## Stage 7 — Cleaning
- [ ] Editable masks and protected-art masks.
- [ ] Bubble interior and flat-background cleanup.
- [ ] Screentone/complex-background inpainting strategy.
- [ ] Manual brush repair, undo/redo and before/after view.
- [ ] Damage regression benchmark.

## Stage 8 — Typesetting
- [ ] Font inventory and glyph coverage checks.
- [ ] Region-aware text measurement and line breaking.
- [ ] Bubble containment and overflow detection.
- [ ] Vertical/horizontal rendering and SFX styles.
- [ ] Editable text/vector layers and visual review.

## Stage 9 — GUI and export
- [ ] Layer/region editor and page comparison modes.
- [ ] Background job queue, progress, cancel and retry.
- [ ] Whole-volume pipeline.
- [ ] Project save/reopen.
- [ ] PNG/JPEG/PDF/CBZ export and round-trip tests.
- [ ] Remove all UI placeholders.

## Stage 10 — Release
- [ ] Linux and Windows package builds.
- [ ] CI matrix and dependency/security audit.
- [ ] End-to-end benchmark report.
- [ ] User guide, troubleshooting and release notes.
- [ ] Release candidate review and owner approval.

## Working agreement
- Use focused branches and small reviewable PRs.
- Link commits and test evidence to the task.
- Never merge to `main` without explicit owner approval.
- If a test cannot run in the available environment, record it as unverified rather than passing.
