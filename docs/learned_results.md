# Learned vision results

Verified CPU workflow: https://github.com/Dinesh0401/PixelGuard-AI/actions/runs/49614417981
Weights and metrics: https://github.com/Dinesh0401/PixelGuard-AI/actions/runs/49614417981/artifacts/16915073535
Commit 82b64b8eb3a598abdac1f49a2409c5a7658d8e81.

Synthetic CNN, 5 epochs: 64 test examples from parameter variations of one raster layout family; TP=32, TN=32, FP=0, FN=0. Accuracy=100%. This is not independent real-world evidence.

Scry paired CNN-attention model, 8 epochs: 156 train, 61 validation, 40 calibration, 54 test pairs. 26/7/7/12 app groups respectively. Lowest validation loss at epoch 1. The corpus was previously inspected in aggregate, so this is exploratory group-held-out evaluation. Test has 23 positives and 31 negatives.

| Method | TP | FP | TN | FN | Reviews |
|---|---:|---:|---:|---:|---:|
| Native pixel | 2 | 6 | 0 | 0 | 46 |
| Normalized pixel | 23 | 27 | 4 | 0 | 0 |
| Always positive | 23 | 31 | 0 | 0 | 0 |
| Siamese attention | 23 | 31 | 0 | 0 | 0 |
| Group-conformal selective | 0 | 1 | 0 | 0 | 53 |

The learned classifier exactly matches the always-positive baseline at the fixed 0.5 threshold. The selective model makes only one automatic decision, which is wrong. Set coverage 53/54 (98.15%) and complete-group coverage 11/12 (91.67%) are not measures of useful automatic accuracy. q=0.8260400891, alpha=0.2, automatic coverage 1/54. The model fails deployment suitability; weights are research artifacts only. Do not tune using these test labels and then claim an untouched test.

Next: diagnose class prevalence across development groups, balanced training and alignment-aware features on separate development data, then freeze before a new independent blind study. The promotion screen is a retrospective engineering safeguard, not a preregistered outcome or proof of safety.
