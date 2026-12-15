# Static portfolio demo

The browser-only demo has no server-side image processing, API keys, external scripts or network calls in its analysis path. It supports controlled canvas fixtures and local PNG/JPEG/WebP comparisons. User image data stays in page memory; JSON export contains scores and region metadata, not the image bytes. Exported metadata may still be sensitive. No DOM evidence is inferred from uploaded images; they always receive review.

Run locally:
```sh
python -m http.server 8000 --directory site
```
Open http://localhost:8000. The static implementation mirrors the RGB and geometric baseline; it is not the Chromium capture service or trained model. It does not establish full cross-language numerical parity.

Public hosting: in repository Settings > Pages, select GitHub Actions as the build source. Open Actions > Static demo > Run workflow, enable publish and run. The workflow tests the site, then deploys only on explicit publish. The GitHub connector does not expose the Pages settings change or workflow dispatch. A live URL is not confirmed until deployment succeeds.

Do not expose the Python browser capture application to untrusted public requests. The static site does not execute uploaded HTML. Images are subject to browser decode and resolution limits; this is a demonstration, not a production-grade service.

## Interactive evidence views
Choose Difference boxes, Difference heatmap, or Before/after wipe. The heatmap uses the maximum absolute RGB channel difference; red/orange pixels exceed the selected threshold. It is not a learned saliency map or a defect severity estimate. Move the wipe slider to reveal the reference on the left and candidate on the right. Adjusting the pixel threshold recomputes the decision and records the threshold in JSON exports. Published research numbers use the original default threshold of 24 and minimum component size of 12; alternate settings are exploratory. Lower thresholds may increase review burden. Uploaded pairs still require review without geometry.
