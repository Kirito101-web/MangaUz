# MangaUz — Quality gates and validation protocol

This file is the source of truth for declaring stages complete.

## Required evidence for every stage

- [ ] Scope and acceptance criteria linked to a GitHub issue.
- [ ] Unit tests cover normal, edge and invalid inputs.
- [ ] Integration tests cover the real module boundary.
- [ ] CI run is green on the target branch.
- [ ] At least one representative real-page test is recorded where applicable.
- [ ] Visual output is inspected at original resolution for image stages.
- [ ] Performance and memory impact are recorded for large inputs.
- [ ] Known limitations and failure modes are documented.
- [ ] No placeholder behavior is described as implemented.
- [ ] Reviewer signs off.

## Benchmark dataset protocol

Use only source pages the project owner has permission to process and retain. Keep the benchmark set versioned and document source/license/permission, language, scan dimensions, page type and annotation version. Split pages into development and held-out evaluation sets; do not tune on the held-out set.

Required categories:
- Japanese vertical dialogue;
- horizontal text and captions;
- furigana and small lettering;
- SFX and stylized lettering;
- screentone and textured backgrounds;
- overlapping art and borderless panels;
- dark, low-contrast and low-resolution scans;
- multi-page consistency and reading order.

## Metrics

| Area | Required measures |
|---|---|
| Panel/bubble/text detection | Precision, recall, F1 and polygon IoU per class |
| OCR | Character error rate (CER), normalized edit distance, line grouping accuracy |
| Reading order | Pairwise ordering accuracy and human correction rate |
| Classification | Per-class precision/recall/F1 and confusion matrix |
| Translation | Human rubric: meaning, naturalness, voice, terminology; document evaluator and sample size |
| Cleaning | Protected-art damage review, mask coverage and human visual score |
| Typesetting | Overflow/clipping rate, region containment, overlap count and human visual review |
| Export | Page count/order, dimensions, color mode, resolution and successful reopen |
| Performance | Wall time/page, peak memory, cancellation latency |

Never publish a metric without dataset size, annotation method, threshold, software/model version and evaluation split.

## Real-page test record template

- Date:
- Commit:
- Dataset/version and permission:
- Page IDs and dimensions:
- Engines/models/versions:
- Settings:
- Command/test:
- Quantitative metrics:
- Visual reviewer:
- Failures and screenshots:
- Regression comparison:
- Decision: pass / conditional pass / fail

## Stage sign-off

| Stage | Automated tests | Real-page benchmark | CI | Reviewer | Status |
|---|---|---|---|---|---|
| 1 Foundation | pending | N/A | pending | pending | planned |
| 2 Import/preprocess | pending | pending | pending | pending | planned |
| 3 Detection | pending | pending | pending | pending | planned |
| 4 OCR | pending | pending | pending | pending | planned |
| 5 Analysis | pending | pending | pending | pending | planned |
| 6 Translation | pending | pending | pending | pending | planned |
| 7 Cleaning | pending | pending | pending | pending | planned |
| 8 Typesetting | pending | pending | pending | pending | planned |
| 9 GUI/export | pending | pending | pending | pending | planned |
| 10 Release | pending | pending | pending | pending | planned |

A stage cannot be marked complete while any required evidence is pending.
