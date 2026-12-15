# Research plan v2

## Related work and novelty boundaries
- Wu et al., WebUI (2023), https://arxiv.org/abs/2301.13280 : 400K rendered pages with UI metadata; useful for element learning, not a defect-label benchmark.
- Region-based Detection of Essential Differences in Image-based Visual Regression Testing (2020), https://doi.org/10.2197/ipsjjip.28.268 : regional comparison precedes our work.
- Zhang et al., Beyond Pixel Diffs (2026 preprint), https://arxiv.org/abs/2607.01728 : UI change captioning and WUICC-bench; change descriptions are not automatically intended/unintended labels.
- Scry Design Diff Eval, https://huggingface.co/datasets/Scrymore/scry-design-diff-eval : independent mobile design/implementation screenshot pairs with human defect annotations; 311 pairs, CC BY 4.0 according to upstream card. This is a domain-shift test, not a web temporal benchmark.
- An empirical study of web visual flakiness (2026), https://doi.org/10.1016/j.jss.2026.112826 : 262 documented cases; motivates temporal filtering.
- Split-conformal background: Angelopoulos and Bates, https://arxiv.org/abs/2107.07511 .

The candidate contribution is **selective multimodal regression triage under distribution and evidence shifts**, not inventing image comparison, DOM inspection, or conformal prediction. No first-ever or state-of-the-art claim is justified.

## Preregistered protocol
Primary outcome: automatic false alerts per 100 negative pairs, with recall including abstentions and coverage reported jointly. Secondary: review burden, category-specific missed detections, p95 capture-to-decision latency, localization IoU. Compare pixel, DOM, fusion, trained image model and calibrated selective model. Evaluate each method only where its required inputs are available; missing evidence must be counted. Separate desktop/mobile and controlled/external results.

The new controlled suite is three authored layout families x two viewports x eight cases = 48 pairs. Its paint-only failure is deliberately outside the DOM checker. This tests a known weakness, not independent real-world generalization.

External phase: acquire licensed source at an immutable revision, preserve credit, construct a JSONL manifest with id, group, split, defect, before, after, before_sha256, after_sha256, source, license. Source screenshots may not be republished unless permitted. Group by source app/domain, deduplicate exact hashes and audit near-duplicates. Use independent human labels and blind adjudication for ambiguous cases. External images are not downloaded or evaluated yet. Do not infer defect labels from change captions. Scry can evaluate image-only detection; do not claim DOM fusion results without comparable DOM.

Freeze model and thresholds before test. Calibrate using one independent sample per group or group-level scores; correlated frames violate ordinary exchangeability. For binary class probability p, s(x,y)=1-p(y|x); q is the ceil((n+1)(1-alpha))-th calibration score, or 1 if rank exceeds n. Predict labels with s<=q, review empty or doubleton sets. Coverage of true label is marginal under exchangeability, not a defect recall guarantee. Report empirical set coverage separately from automatic decision coverage.

External evaluator: python -m pixelguard.external data/pairs.jsonl. It verifies hashes and group/split separation and runs the frozen image-only baseline. It does not fetch data, train a model or reproduce Scry's original box metric.

Before competition: publish dataset manifest hashes, software/browser versions, fixed seed, all predictions, confidence intervals by independent app group, representative false negatives and a local live demo. Obtain third-party annotation before reporting independent label reliability. 
