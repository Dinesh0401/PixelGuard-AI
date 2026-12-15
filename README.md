# PixelGuard AI

Evidence-aware visual regression testing for dynamic web applications.

**Research question:** Can combining screenshot differences with browser geometry and temporal persistence reduce false alarms from legitimate UI changes without missing actionable visual defects?

## Scope
The initial prototype compares aligned screenshots from a controlled viewport, localizes changes, and uses browser geometry to distinguish clipping, overlap and off-screen elements from unexplained visual differences. It can abstain when evidence is incomplete. It is not a trained neural network, accessibility certification or causal proof of a CSS bug.

## Roadmap
1. Reproducible pixel and geometry baselines.
2. Controlled HTML/CSS fault injection and held-out template evaluation.
3. Temporal filtering and calibrated abstention.
4. Learned visual features with a CPU baseline and GPU experiments.
5. Local browser capture, interactive demo and CI integration.

## Scientific discipline
Compare against pixel-only and DOM-only baselines; report false positives, recall, F1, localization IoU, coverage and latency. Hold out entire website templates. Keep test data separate from threshold selection. Publish negative findings as well as improvements.

See the implementation and research notes as they land. No competition outcome or performance is claimed.
