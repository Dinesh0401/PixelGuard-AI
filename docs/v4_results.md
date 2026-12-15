# V4 development ablation

Verified workflow: https://github.com/Dinesh0401/PixelGuard-AI/actions/runs/49615880571 .
No calibration or test scoring was performed. Development training: 122 positives / 34 negatives; validation: 57 positives / 4 negatives.

| Method | TP | FP | TN | FN | Recall | False alert rate |
|---|---:|---:|---:|---:|---:|---:|
| Unaligned | 57 | 4 | 0 | 0 | 100% | 100% |
| Unaligned balanced | 15 | 0 | 4 | 42 | 26.32% | 0% |
| Aligned balanced | 19 | 0 | 4 | 38 | 33.33% | 0% |

Alignment features recover four positives compared to balanced unaligned features in this small validation set. The false-alert denominator is only four; zero observed false alerts is not evidence of a low population error rate. The aligned classifier misses 38/57 positives and is not eligible for promotion. The methods are diagnostic, not production models. Do not tune on the previously inspected test partition. Obtain a fresh, more diverse blinded corpus before model selection claims.
