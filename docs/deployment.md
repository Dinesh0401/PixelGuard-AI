# Local deployment

Build: docker build -t pixelguard:local .
Run: docker run --rm -p 127.0.0.1:8501:8501 pixelguard:local
Open http://127.0.0.1:8501.

The container runs as nonroot and renders controlled local fixtures. Bind to localhost. This is not a hardened multi-tenant service. Do not expose it publicly without authentication, network controls, resource limits, browser sandbox review, and screenshot data retention rules. No cloud hosting account or public URL has been provisioned.

The separate demo workflow tests a UI interaction and container health plus one real Chromium capture. Health alone does not prove feature correctness. The learned weights are not embedded in the container; the demo uses the explicitly described rule-based fusion pipeline.
