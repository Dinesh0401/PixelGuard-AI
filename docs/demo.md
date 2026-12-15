# Competition demonstration

Install: python -m pip install -e ".[dev,browser,demo]"
Install Chromium: python -m playwright install chromium
Run: streamlit run pixelguard/demo.py --server.address 127.0.0.1

Demonstrate a clean checkout, then an intentional copy or theme change, then clipping, overlap, broken image and low contrast. Finish with paint_failure: DOM-only misses this injected failure and fusion should refer it for human review. Do not call referral a correct positive detection. Change the viewport and layout to show the same pipeline with different renders.

Use the displayed captured screenshots, actual measured cold browser latency, decision ablation, and JSON export. The demo is live on-demand browser rendering, not a constant-FPS video stream. Use python -m pixelguard.monitor for the earlier controlled temporal replay.

Independent evaluation is a separate workflow: Scry images are never rendered as HTML or inserted into the demo. Publish external numbers only after the workflow completes; mobile image-only results cannot establish DOM fusion performance.
