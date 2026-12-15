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
The training script writes weights and measured metrics into `artifacts/cnn/`. CNN performance is not claimed until actually trained and independently evaluated.

## Research and results
- [Mathematical derivation](docs/mathematics.md)
- [Experiment protocol and demo gates](docs/experiment_protocol.md)
- [Verified initial CI results](docs/initial_results.md)

Initial synthetic experiment: 15 tests passed, Chromium overlap smoke check passed, 20 pairs. Pixel-only produced five false automatic alerts; geometry and fusion produced zero. Geometry-only had 100% coverage versus 75% for fusion. These fixtures deliberately define positive examples by geometry. No production superiority is established.

## Boundaries
This prototype assumes a controlled viewport, DPR=1, stable element identities and explicitly comparable peers. It does not establish CSS causality, certify accessibility, detect every possible visual defect, or provide a validated live FPS guarantee. Browser experiments use local generated HTML, not authenticated websites. Do not expose sensitive screenshots.

## Next research milestones
1. Diverse independently authored website families and human-labeled expected changes.
2. Text clipping, contrast, broken images, intentional overlays and responsive reflow.
3. Learned visual model evaluation, validation-only calibration and error analysis.
4. Event-level temporal benchmark, capture-to-decision latency and safe CI integration.
5. Deployment packaging and competition demo with reproducible evidence.

No competition outcome is guaranteed.
