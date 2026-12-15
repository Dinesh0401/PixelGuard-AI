# PixelGuard AI

Evidence-aware visual regression testing for dynamic web applications.

**Research question:** Can screenshot differences, browser geometry and temporal persistence reduce false automatic alerts from legitimate UI changes without missing actionable defects?

## Implemented
- Aligned RGB difference masks and connected-component localization.
- Explicit peer overlap and off-viewport geometry evidence.
- Conservative fusion with human-review abstention.
- Deterministic synthetic fixtures and comparative evaluation.
- Chromium fault injection, JSON reports, local HTML evidence dashboard and temporal replay.
- Optional paired-image CNN training baseline (not integrated into fusion).
- Unit tests and CI smoke checks.

## Quickstart
Python 3.10 or newer. Create a virtual environment if desired.

```sh
git clone https://github.com/Dinesh0401/PixelGuard-AI.git
cd PixelGuard-AI
python -m pip install -e ".[dev,browser]"
python -m pytest -q
python -m pixelguard.benchmark --count 20
python -m playwright install chromium
python -m pixelguard.browser --case overlap
python -m pixelguard.report
python -m pixelguard.monitor
```

Open `artifacts/browser/report.html` in a local browser. Change the case to `unchanged`, `color_change`, or `offscreen` for comparison. The replay streams controlled browser observations as JSON lines; it is not a production website monitor.

To analyze a pair of local images with comparable geometry metadata:
```sh
pixelguard artifacts/browser/before.png artifacts/browser/after.png --before-elements artifacts/browser/before-elements.json --after-elements artifacts/browser/after-elements.json
```
Without geometry, the engine abstains.

Optional learned baseline:
```sh
python -m pip install -e ".[learned]"
python -m pixelguard.learned --epochs 5 --device auto
```
The training script writes weights and measured metrics into `artifacts/cnn/`. CNN training has been executed; see [learned results](docs/learned_results.md) for the synthetic success and external failure.

## Research and results
- [Mathematical derivation](docs/mathematics.md)
- [Experiment protocol and demo gates](docs/experiment_protocol.md)
- [Verified initial CI results](docs/initial_results.md)

Initial synthetic experiment: 15 tests passed, Chromium overlap smoke check passed, 20 pairs. Pixel-only produced five false automatic alerts; geometry and fusion produced zero. Geometry-only had 100% coverage versus 75% for fusion. These fixtures deliberately define positive examples by geometry. No production superiority is established.

## Boundaries
This prototype assumes a controlled viewport, DPR=1, stable element identities and explicitly comparable peers. It does not establish CSS causality, certify accessibility, detect every possible visual defect, or provide a validated live FPS guarantee. Browser experiments use local generated HTML, not authenticated websites. Do not expose sensitive screenshots.

## Outstanding research and release gates
1. Fresh blinded independent web pairs with DOM evidence and independent human labels.
2. Learned model generalization meeting frozen promotion criteria.
3. Wider fault coverage and field latency evaluation.
4. Public hosting configuration and security review.
5. Manuscript review before submission.

No competition outcome is guaranteed.

## Research v2
Read [research plan and prior work](docs/research_v2.md) and [live demo](docs/demo.md).

```sh
python -m pixelguard.site_benchmark
python -m pip install -e ".[demo]"
streamlit run pixelguard/demo.py --server.address 127.0.0.1
```

The expanded suite renders three authored layouts at two viewports with eight cases each, including a paint-only fault that the DOM checker cannot see. These are controlled fixtures, not independent website data.

Independent mobile-domain evaluation (199 MB upstream dataset; image-only):
```sh
python -m pip install -e ".[external]"
python -m pixelguard.scry
```
The Scry dataset is pinned to revision b97d030c3ed977a9cdcc1d749f844a42f0213377. The workflow publishes per-pair predictions and app-cluster confidence intervals. The external pixel benchmark succeeded; see [external results](docs/external_results.md). For independent web pairs, use the hash-checked JSONL evaluator described in the research plan.

Split-conformal primitives were subsequently evaluated on the trained external model; see V3 results.

## Research v3
- [Controlled V2 results](docs/v2_results.md)
- [Paired attention architecture and group calibration](docs/model_protocol.md)
- [Independent blinded web study protocol](docs/independent_web_study.md)
- [Local Docker deployment](docs/deployment.md)
- [Competition pitch and judge Q&A](docs/competition_pitch.md)

```sh
python -m pip install -e ".[learned,external]"
python -m pixelguard.train_external --epochs 8
python -m pixelguard.event_benchmark
```

The learned Scry experiment reuses the upstream test corpus with disjoint app groups and is exploratory, not a fresh blinded test. Group calibration is conservative with few calibration groups. See [verified learned-model results](docs/learned_results.md). The external model matches the always-positive baseline and is not eligible for promotion. The rule-based local demo remains separate from research-only model weights.

Run the retrospective research promotion screen on generated metrics:

```sh
python -m pixelguard.promotion artifacts/siamese/metrics.json
```

Passing this screen is not production approval. Independent web data and human adjudication remain outstanding.

## Developer workflow and completion audit

Compare trusted, self-contained HTML builds locally:
```sh
python -m pixelguard.local_site examples/local_site/before.html examples/local_site/after.html examples/local_site/config.json
```
Open `artifacts/local-site/report.html`. Append `--gate` to block suspected defects or unresolved reviews in CI. External resources are blocked. See [local site guide](docs/local_site.md).

- [V4 measured development ablation](docs/v4_results.md)
- [Technical research manuscript draft](docs/research_manuscript.md)
- [Completion and release audit](docs/completion_audit.md)

The local research prototype, reproducible experiments, interactive dashboard and Docker deployment are implemented. The learned model remains blocked; a fresh independently adjudicated web dataset and public hosting are not complete. The paper is a draft, not a submitted or peer-reviewed publication.

## Browser-only portfolio demo

```sh
python -m http.server 8000 --directory site
```

Open http://localhost:8000. Compare built-in controlled scenarios or your own same-size screenshots without uploading them. The static demo uses deterministic image/geometry rules, not learned inference. [Public demo and GitHub Pages setup](docs/public_demo.md). Pages publication requires repository settings and an explicit workflow dispatch; no public URL is claimed yet.

## Release candidate and independent study
The [release packaging workflow](https://github.com/Dinesh0401/PixelGuard-AI/actions/runs/49619857213) successfully built and installed the package in a clean environment at its recorded commit. It publishes package archives, dependency versions and SHA-256 checksums as workflow artifacts, not a public PyPI release.

The [independent web study protocol](docs/independent_web_study.md) includes commands to collect hash-verified captures, generate separate blinded reviewer archives, adjudicate returned labels and run the frozen evaluator. No human labels or new independent results have been fabricated. See [release checklist](docs/release_checklist.md).

The independent-study tooling now includes a local Streamlit reviewer interface and an explicit cost model for false alarms, missed defects and human review. See the [study protocol](docs/independent_web_study.md) for commands and assumptions. No reviewer performance is claimed before real data are collected.

## Interactive visual and responsive add-ons
The static lab now provides an adjustable RGB threshold, difference heatmap and before/after wipe. The local CLI supports a multi-viewport release gate with individual screenshot and provenance reports. See [static demo](docs/public_demo.md) and [responsive matrix](docs/local_site.md). These are interpretable engineering tools, not evidence that the experimental learned model has improved.

## Release history
Record verified responsive matrix reports in a local SQLite database, compare comparable releases and export an HTML history report. Explicit review acknowledgements are separate from automatic CI decisions and cannot approve suspected defects. See [release history guide](docs/release_history.md).
