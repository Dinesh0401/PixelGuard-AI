# V4 development experiment

The prior neural network collapsed to the constant positive baseline on Scry. Do not tune against its previously examined test predictions. This experiment only fits training groups and scores validation groups from the existing partition. Neither calibration nor test scores are generated.

## Registration
Convert to grayscale, preserve aspect ratio with a 96x96 canvas and a validity mask. Search integer shifts (dx,dy) in [-3,3]^2. For common valid pixels I, minimize mean absolute error plus 0.2*(1 - overlap), where overlap is |I| / max(valid count in reference, valid count in candidate). Require overlap >= 0.5. No wraparound. Prefer smaller shifts when costs tie. This is translation-only, not scale or nonrigid matching, and alignment can conceal genuine movement defects. Include both unaligned and aligned statistics so that a learned model can use either.

## Ablations
1. Five unaligned residual statistics and logistic regression.
2. Same features with inverse-frequency class weights.
3. Balanced logistic regression with all 15 features including aligned residuals, shift magnitude, valid overlap, edge-energy difference and mask-size difference.

Fit feature standardization on training rows only. The balanced class weights are n/(2*n_c). Fix C=1, seed=42, decision threshold 0.5. Compare development validation performance; no independent test claims. This is a simpler diagnostic than retraining a deep model on a very small, imbalanced dataset. A fresh blind test is required before promotion.

Run: pip install -e ".[external]" "scikit-learn>=1.5,<2"
Then: python -m pixelguard.development_experiment
