# Initial results — 2026-12-15

Source: [GitHub Actions run 49612259581](https://github.com/Dinesh0401/PixelGuard-AI/actions/runs/49612259581), commit 3ca3e2299cd5370b3439294732f8040e326e05d0.

- 15 tests passed; Chromium overlap smoke assertion passed.
- 20 synthetic 320x200 screenshot pairs, five parameter variations, four cases per variation.
- Mean fusion analysis latency: 5.84 ms on this CI runner. This excludes browser capture and is not a live FPS result.

| Method | TP | FP | TN | FN | Negative reviews | Coverage |
|---|---:|---:|---:|---:|---:|---:|
| Pixel | 10 | 5 | 5 | 0 | 0 | 100% |
| Geometry | 10 | 0 | 10 | 0 | 0 | 100% |
| Fusion | 10 | 0 | 5 | 0 | 5 | 75% |

All methods found all injected positive cases. Geometry alone was strongest on this artificial geometry-defined dataset. Fusion avoided false automatic alerts compared to pixel differencing, but referred all benign color changes for review. The experiment therefore does not establish that fusion improves on geometry or reduces human review effort. No external-site or learned-model results exist at this point.
