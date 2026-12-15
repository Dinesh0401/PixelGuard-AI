# Independent mobile benchmark

Verified run: https://github.com/Dinesh0401/PixelGuard-AI/actions/runs/49613634773
Predictions and cluster bootstrap artifact: https://github.com/Dinesh0401/PixelGuard-AI/actions/runs/49613634773/artifacts/16915960903

Dataset: Scrymore Scry Design Diff Eval, revision b97d030c3ed977a9cdcc1d749f844a42f0213377, CC BY 4.0. Credit: https://huggingface.co/datasets/Scrymore/scry-design-diff-eval . All 311 pairs, 52 app groups, 234 positive and 77 negative pairs. External mobile design-versus-implementation task, not the upstream box-localization metric.

| Method | TP | FP | TN | FN | Review | Coverage | Recall | Precision |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Native pixel | 6 | 11 | 0 | 0 | 294 | 5.47% | 2.56% | 35.29% |
| Normalized pixel | 234 | 71 | 6 | 0 | 0 | 100% | 100% | 76.72% |

Normalized pixel false-alert rate 92.21%, app-cluster bootstrap 95% percentile interval 87.30%–98.28% (1000 replicates). Native refuses mismatched image sizes. Normalization to 160x320 rescales both axes and may distort layout. Recall alone is misleading: normalized pixel flags 305 of 311 pairs. This is a negative result and motivates alignment-aware semantic features, not an external validation of our fusion model. No DOM data or temporal sequences were available. No threshold was retuned on this external test. Use a separate development dataset for future improvements; disclose reuse of this public benchmark.
