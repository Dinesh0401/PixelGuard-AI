# Experiment protocol

## Claims and baselines
Primary hypothesis: fusion can reduce automatic false alerts versus raw pixel differencing while maintaining recall when geometry is available. Do not count abstentions as correct. Geometry-only may outperform fusion on geometry-defined faults; report that outcome rather than hide it.

Compare pixel-only, geometry-only, fused and paired-image CNN. The CNN is a separate image-only baseline trained on synthetic pairs, not part of the decision engine. Train on templates 0–63, validate on 100–115, test on 200–215. These are parameter variations of one layout family, not independent real websites. Real evaluation must hold out complete website families and include non-geometric faults.

Report TP/FP/TN/FN, positive/negative reviews, recall including reviews, coverage, precision, selective risk, false-alert rate and p50/p95 end-to-end latency. Report sample counts and confidence intervals across independently sampled sites once available. Do not infer generalization from synthetic fixtures.

## Challenge scenarios
Add real browser cases: expected copy change, loading animation, intentional overlay, responsive reflow, overflow, text clipping, missing image, font fallback, dark theme, dynamic ad, cross-browser differences. Human annotation of whether the change is expected is required. Record viewport, DPR, browser version, expected state and screenshot digests.

## Demo gates
1. Show a reproducible clean page and intentional color change (review).
2. Inject overlap and offscreen defects; highlight evidence.
3. Demonstrate an existing violation is not automatically a new regression.
4. Explain why review is not equivalent to acceptance.
5. Train and compare CNN only after dependencies are available; report actual results.
6. Publish a blinded independent-site benchmark and latency before claiming production readiness.

Privacy: local fixtures only by default. Never capture authenticated customer screens without permission. Screenshots may contain secrets. No automatic CSS edits or accessibility certification.
