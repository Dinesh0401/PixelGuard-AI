# Compare your own builds

Use trusted, self-contained local HTML snapshots with inline styles/assets. Network requests are blocked; external assets, authentication and complex dynamic applications are unsupported. Use the same viewport and explicit stable peer selectors. The browser is not an untrusted-code sandbox.

Install: python -m pip install -e ".[browser,dev]"
Then: python -m playwright install chromium

Run:
```sh
python -m pixelguard.local_site examples/local_site/before.html examples/local_site/after.html examples/local_site/config.json
```
Open artifacts/local-site/report.html. The example intentionally overlaps two buttons.

To enforce a CI gate, append --gate. Exit 0 means no detected regression; exit 2 means review or suspected defect; unexpected errors exit nonzero. This does not guarantee UI correctness. New/missing/hidden configured elements are reviewed. Configure explicit groups to exclude intentional overlays. A human should inspect the report before approval.

This mode uses geometry and pixel evidence only; the advanced controlled demo additionally checks marked clipping, contrast and image failures. It does not load external URLs, upload screenshots, or automatically edit CSS.

Blocked routed resource requests now require review, even if the two incomplete screenshots look identical. Reports retain counts, not URLs. This is a conservative completeness check, not a network security boundary: browser routing is not a sandbox against malicious HTML. Use only trusted self-contained builds.

## Responsive matrix
Run the same two trusted builds at multiple viewport sizes:
```sh
python -m pixelguard.viewport_matrix examples/local_site/before.html examples/local_site/after.html examples/local_site/config.json examples/local_site/viewports.json --output artifacts/viewport-matrix
```
Open artifacts/viewport-matrix/index.html for an aggregate summary and per-viewport evidence reports. Add --gate to reject a suspected defect or review at any viewport. Each run requires a new output directory to avoid stale results. This checks viewport sizes, not actual mobile hardware or cross-browser rendering.

For engine-specific regressions, install all three Playwright engines and pass --engines:
```sh
python -m playwright install chromium firefox webkit
python -m pixelguard.viewport_matrix examples/local_site/before.html examples/local_site/after.html examples/local_site/config.json examples/local_site/viewports.json --engines chromium firefox webkit --output artifacts/cross-browser-matrix
```
The reference and candidate are compared within each engine; screenshots from different engines are not treated as interchangeable. The report records the engine and its version. With three viewports and three engines, nine comparisons are performed. This is not equivalent to testing branded Safari/Chrome releases, physical devices, or every rendering configuration. See the dedicated cross-browser workflow for verification status.
