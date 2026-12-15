# PixelGuard AI: Selective Visual Regression Triage with Screenshot and Browser Evidence

**Technical manuscript — draft, not peer reviewed.** Author/affiliation and contribution statements require owner verification before submission. No claims of priority or award outcome.

## Abstract
Visual regression testing can confuse legitimate appearance changes with defects; DOM-only inspection can miss paint failures. We implement an interpretable selective triage pipeline that combines image differences with explicitly scoped browser geometry and semantic evidence, deferring unsupported changes for human review. On 48 controlled Chromium-rendered pairs, pixel differencing produced 12 false alerts, DOM-only inspection incorrectly accepted six defects, and fusion made no incorrect automatic decisions while referring 18 pairs for review. Fusion's automatic recall was 80%, with 62.5% coverage. External image-only experiments on 311 mobile design/implementation pairs and exploratory group-held-out learned experiments reveal substantial domain-shift and class-imbalance failures. The system is a reproducible research prototype, not a validated production classifier.

## 1. Problem and related work
Image comparison, regional detection, UI captioning and conformal inference precede this project. The candidate contribution is a selective multimodal integration and evaluation protocol with explicit failure reporting, not invention of these techniques. See research_v2.md for the source list. Independent citation verification and a comprehensive literature review are required before paper submission.

## 2. Methods
For aligned RGB screenshots, mark pixels where max channel absolute difference exceeds 24; localize four-connected components of at least 12 pixels. Geometry uses intersection area, overlap/minimum box area and off-viewport fraction. Compare current findings against the approved reference; new or worsened violations are eligible evidence. Browser checks extend this to opt-in clipping, broken images and opaque sRGB contrast. Page-level fusion flags corroborated image and DOM changes, reviews uncorroborated changes and accepts only when no qualifying evidence is found. These are heuristic scores, not probabilities. See mathematics.md for definitions and assumptions.

Temporal filtering requires k of n positive observations for a tracked event. Group-conformal sets use maximum per-app nonconformity and a finite-sample order statistic; their coverage assumption is exchangeability of complete groups. Set coverage differs from decision coverage and does not certify reliability.

## 3. Evaluation
Controlled fixtures use three authored layout families, two viewports and eight scenarios (48 pairs: 30 positives and 18 negatives). Pixel-only: TP30 FP12 TN6 FN0. DOM-only: TP24 FP0 TN18 FN6. Fusion: TP24 FP0 TN6 FN0, six positive reviews and 12 negative reviews. Recall counts positive reviews in the denominator. Selective risk is errors among automatically decided pairs. Shared capture+analysis p50/p95: 59.42/152.87 ms; not sustained FPS.

Temporal authored sequences: 2/32 false alert frames without filtering, 0/32 with filtering; two persistent events detected by both, with 2–3 frame delay after filtering.

External Scry (CC BY 4.0, 311 pairs from 52 apps): normalized pixel comparison generated 71 false alerts among 77 controls, with 100% recall. Native comparison abstained on 294 mismatched-size pairs. App-cluster bootstrap interval for normalized false-alert rate: 87.30–98.28%. No DOM data exists in this benchmark.

CNN synthetic test: 64/64 correct on parameter variations of one raster family. External exploratory paired attention test (54 pairs; disjoint app groups within reused corpus): identical to always-positive baseline, 23 TP and 31 FP. Group-calibrated model reviewed 53/54 and made one wrong automatic decision. Prediction-set coverage 98.15%, automatic coverage 1.85%. Both learned models remain research-only. Alignment-aware balanced development classifier recovered 19/57 validation positives, compared with 15/57 for unaligned balanced features; only four validation controls were available. No fresh independent model evaluation exists.

## 4. Limitations and threats to validity
Fault injection is not equivalent to naturally occurring faults. Ground truth for controlled cases is authored by the experiment designer. Small group counts, imbalanced groups, reused external corpus, mobile/web domain mismatch, coarse image features, viewport assumptions, and intentional overlays limit external validity. Geometry cannot prove causality or accessibility compliance. Human review incurs cost and may itself be imperfect. No field deployment, production SLA or validated localization accuracy is claimed.

## 5. Conclusion
Selective evidence fusion offers an auditable alternative to automatic binary decisions in controlled scenarios, but increases review burden. External learned experiments fail promotion criteria. The next scientific gate is blinded human-adjudicated independent web evidence with complete screenshot/DOM provenance. The runnable local software and reproducibility artifacts are complete enough for a prototype demonstration; the research claim remains provisional.

## Reproducibility
Run the commands in README.md. Verified runs: [controlled](https://github.com/Dinesh0401/PixelGuard-AI/actions/runs/49613514527), [external](https://github.com/Dinesh0401/PixelGuard-AI/actions/runs/49613634773), [learned](https://github.com/Dinesh0401/PixelGuard-AI/actions/runs/49614417981), [temporal](https://github.com/Dinesh0401/PixelGuard-AI/actions/runs/49614597937), [development](https://github.com/Dinesh0401/PixelGuard-AI/actions/runs/49615880571), [deployment](https://github.com/Dinesh0401/PixelGuard-AI/actions/runs/49615135066).
