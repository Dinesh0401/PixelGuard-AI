# Independent web evaluation protocol

Status: not yet collected. Authored fixtures and Scry mobile images are not this study.

Recruit two reviewers and a third adjudicator. Obtain permission to capture at least 10 unrelated web application families (prefer licensed open-source apps at pinned commits). A maintainer or independent contributor supplies expected changes and naturally occurring regression pairs. Separate families by project identity and avoid common templates across partitions. Do not record credentials or personal data. Record source, license, commit, viewport, browser, device scale, screenshots, comparable DOM evidence and expected user intent. Freeze the model, preprocessing and thresholds before opening the blind test labels.

Target at least 100 pairs as a feasibility target, not a statistical power guarantee. Include both benign expected changes and genuine defects. Report class balance, app-level uncertainty, category coverage and reviewer agreement. Reviewers label independently without predictions; adjudicator resolves discrepancies with a reason. JSONL fields: id, reviewer_a, reviewer_b (Boolean), adjudicated (Boolean if disagreement), adjudication_reason. Run python -m pixelguard.annotation annotations.jsonl. Cohen's kappa can be undefined with constant labels; do not replace it with 1. No consensus manifest is released for unresolved rows. Merge resolved labels by ID into the hash-checked image-pair manifest and retain the original reviewer records privately.

Primary outcomes: false automatic alerts per 100 controls, missed automatic acceptances per 100 positives, review rate, and recall counting reviews as not automatically detected. Secondary: latency, localization IoU if independently annotated boxes exist, and app-group bootstrap intervals. Report exact counts and denominator. The existing external evaluator is image-only; the new geometry-only multimodal evaluator uses a standardized opt-in snapshot format (see below). It does not yet evaluate clipping, contrast or broken images. This is a recruitment and data protocol, not evidence of completed human review.

## Multimodal offline evaluator
Add optional before_snapshot, after_snapshot, before_snapshot_sha256 and after_snapshot_sha256 fields to each image manifest record. Each snapshot is JSON with viewport [width,height], dpr=1, and elements: a list of objects with key, group, box {x,y,width,height}, and optional allow_overlap. Stable keys and explicitly comparable peers must be collected by the data owner. Do not include secrets. Missing snapshots, empty snapshots, or mismatched element identity cause geometry/fusion review rather than silent rejection. A mismatched image size causes all methods to review. Files are hash-verified. The two-reviewer annotation file must contain exactly the test pair IDs and the resolved labels must match the manifest. Run python -m pixelguard.web_study pairs.jsonl annotations.jsonl. This evaluates pixel and geometry baselines and hardened spatial fusion (method_version spatial-fusion-v2; freeze the source commit before opening test labels); it does not measure causal CSS localization. No external web pairs have been collected yet.

See [release checklist](release_checklist.md) for collecting valid snapshot sidecars from trusted local builds. Do not expose automatic reports to blinded reviewers.

## Collection and reviewer handoff
For each permitted independently sourced pair, run the local comparator with a separate output folder. Then collect its image and geometry files using:
```sh
python -m pixelguard.study_collection collect artifacts/local-site study --pair-id example-001 --group app-family --source "source reference" --license "license reference" --revision "immutable revision" --expected-change "Describe intended behavior without revealing defect labels"
python -m pixelguard.study_collection prepare study
```
Repeat collect before prepare. Send reviewer_a.zip and reviewer_b.zip to different human reviewers separately. Each archive includes only screenshots and a blank labels.jsonl; no geometry, predictions, or automatic report. Each reviewer returns labels.jsonl with Boolean defect decisions, independently. Save as separate files. If labels disagree, a third adjudicator provides JSONL entries with id, defect (Boolean), and reason. Then:
```sh
python -m pixelguard.study_collection finalize study reviewer-a.jsonl reviewer-b.jsonl --adjudications adjudications.jsonl
python -m pixelguard.web_study study/manifest.jsonl study/annotations.jsonl
```
Omit --adjudications if no disagreements. A finalized directory is not overwritten. Keep the dataset and reviewer information private unless explicitly licensed for release. The collector verifies file hashes and prevents accidental exposure of predictions; it cannot prove independent authorship, genuine human participation, or whether the provided expected-change description is unbiased. The example commands are instructions, not a collected study.

## Local reviewer application
Extract your own reviewer archive into a private directory. Install the project with the demo extra and run:
```sh
python -m pip install -e ".[demo]"
streamlit run pixelguard/reviewer.py --server.address 127.0.0.1 -- /path/to/extracted-packet
```
Select each pair, read the intended change, and independently label whether the candidate has a defect. Export labels only after all pairs are answered. Do not share the other reviewer's answers. Session state is not durable; export before closing. The interface has no model predictions. It has not been used for a real human study yet.

## Review burden and cost
For observed confusion counts and assumptions about the cost of false alarms (a), missed defects (b), review (c), reviewer sensitivity (s) and specificity (t), calculate
`a*(FP + (1-t)*review_negative) + b*(FN + (1-s)*review_positive) + c*(review_positive + review_negative)`.
The assumptions are not measured human performance. Report them explicitly and vary them in sensitivity analysis. Example:
```sh
python -m pixelguard.review_cost artifacts/web-study.json --false-alert-cost 1 --missed-defect-cost 10 --review-cost 0.5 --reviewer-sensitivity 0.9 --reviewer-specificity 0.9
```
