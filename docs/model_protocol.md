# Learned model protocol

The Scry upstream test set was previously evaluated with pixel baselines. The learned experiment reuses it under a deterministic app-group split; it is exploratory, not a new blinded independent benchmark. No future tuning on these held-out groups should be described as untouched testing.

## Architecture
Aspect-ratio-preserving letterbox to 128x128; RGB plus binary valid-pixel mask. A shared three-layer convolutional encoder produces 16 spatial tokens per image, each 48-dimensional. Concatenate reference, candidate, and absolute feature difference into 144-dimensional tokens; linearly project to 64 dimensions, add learned positional embeddings, and apply one 4-head transformer encoder. Average tokens, apply layer normalization and a scalar logit.

For logits z and labels y, binary cross-entropy is log(1+exp(z)) - yz, implemented stably with BCEWithLogitsLoss. Optimize with AdamW. Select minimum validation loss; use test only after selection and calibration. The attention model is not explicit registration and does not produce validated defect boxes.

## Group calibration
For each calibration app group, compute the maximum nonconformity score 1-p(y|x) across all its examples. Rank k=ceil((G+1)(1-alpha)), q=ordered maximum score at rank k, or 1 if k>G. A singleton prediction set permits a decision; otherwise review. This gives simultaneous within-group marginal coverage only if complete groups are exchangeable. With 52 total app groups the calibration partition has only seven groups; alpha=.2 is intentionally conservative and may produce near-total abstention. Report both per-pair and whole-group set coverage, plus automatic decision coverage. Never substitute one for another.

Compare native pixel, resized pixel, always-positive, uncalibrated paired attention and selective paired attention on identical held-out app groups. Report negative findings even if the network collapses to majority prediction. App-cluster bootstrap is descriptive and small sample uncertainty is substantial. Input labels and source are inherited from upstream; no independent new annotation was performed.

## Next verification gate
Acquire independently authored web application families with DOM and human labels; freeze trained model and thresholds before collecting blinded test annotations. Evaluate benign changes, paint failures, real responsive faults and temporal events. This external mobile data cannot establish multimodal web performance.
