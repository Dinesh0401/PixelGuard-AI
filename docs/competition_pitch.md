# Competition pitch (three minutes)

0:00–0:30: A CSS deployment can break a checkout without breaking functional tests. Raw screenshot comparison flags intentional changes, while geometry inspection misses some paint failures.

0:30–1:15: Show the local lab on a clean page, intentional copy change, overlap, and a paint-only failure. Explain screenshot/DOM corroboration and review as a distinct outcome. Never claim red boxes are exact defect segmentation.

1:15–2:00: Show the verified 48-pair controlled experiment: pixel-only 12 false alerts; DOM-only six missed positives; fusion zero wrong automatic decisions but 18 reviews. Fusion automatically detected 24/30 defects. Explain review burden, not just precision.

2:00–2:35: Show the external 311-pair Scry benchmark. Normalized pixel differencing flagged 71/77 controls. Discuss domain shift and why recall alone is misleading. Learned and calibration results must be added only after verified execution, with majority baseline and coverage.

2:35–3:00: Explain deployment boundaries and the blind independent web study needed before product claims. Finish with the research contribution: evidence-aware triage, auditable failure analysis, and reproducibility.

## Judge questions
- Novelty? A candidate integration and evaluation contribution; no first-ever claim.
- Why not DOM alone? Paint failure is outside its opted-in geometry checks.
- Why not pixel alone? It flags many legitimate changes.
- Is review a correct detection? No; recall includes reviews in its denominator.
- Is conformal coverage a safety guarantee? No, it assumes exchangeable groups and covers label sets, not necessarily correct automatic decisions.
- Why use mobile data? It provides independent image-only domain-shift evidence, not validation of web multimodal fusion.
- Is it live? On-demand Chromium capture and a local interactive demo, not certified continuous production FPS.
