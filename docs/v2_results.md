# V2 controlled browser results

Verified run: https://github.com/Dinesh0401/PixelGuard-AI/actions/runs/49613514527
Commit: eb3d2da689b0d9cb4eb4b8720da6038020ce2188.

25 unit tests passed. 48 screenshot pairs, 3 authored families, 2 viewport widths, 8 cases. 30 positives and 18 negatives.

| Method | TP | FP | TN | FN | Positive reviews | Negative reviews | Coverage |
|---|---:|---:|---:|---:|---:|---:|---:|
| Pixel | 30 | 12 | 6 | 0 | 0 | 0 | 100% |
| DOM | 24 | 0 | 18 | 6 | 0 | 0 | 100% |
| Fusion | 24 | 0 | 6 | 0 | 6 | 12 | 62.5% |

Recall including abstentions: 100%, 80%, 80%. Precision: 71.43%, 100%, 100%. Fusion refers 18 of 48 observations; review is not success. Selective risk on automatically decided pairs: 25%, 12.5%, 0%. Shared warm-browser capture plus all-method analysis latency p50 59.42 ms, p95 152.87 ms; not independent method timing or sustained FPS.

The known paint-only scenario tests the DOM baseline's blind spot. This is not independent web evidence and does not establish a generalization or safety guarantee. Future work must reduce review burden without increasing missed defects and evaluate external labels. External mobile evaluation is separately configured.
