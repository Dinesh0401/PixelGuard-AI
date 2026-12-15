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
