"""Render a local HTML dashboard from controlled browser artifacts."""
import argparse
import base64
from html import escape
from pathlib import Path
import json
from PIL import Image, ImageDraw
from io import BytesIO


def uri(image):
    out=BytesIO()
    image.save(out,format="PNG")
    return "data:image/png;base64,"+base64.b64encode(out.getvalue()).decode("ascii")


def render(folder):
    folder=Path(folder)
    data=json.loads((folder/"report.json").read_text(encoding="utf-8"))
    with Image.open(folder/"before.png") as img:
        before=img.convert("RGB")
    with Image.open(folder/"after.png") as img:
        after=img.convert("RGB")
    annotated=after.copy()
    draw=ImageDraw.Draw(annotated)
    for region in data["regions"]:
        x,y,w,h=(region[k] for k in ("x","y","width","height"))
        draw.rectangle((x,y,x+w-1,y+h-1),outline="#e11d48",width=2)
    rows="".join("<tr><td>"+escape(f["kind"])+"</td><td>"+
                 escape(", ".join(f["keys"]))+"</td><td>"+
                 f'{f["score"]:.3f}'+"</td></tr>" for f in data["findings"])
    if not rows:
        rows='<tr><td colspan="3">No corroborated geometry findings</td></tr>'
    status=escape(data["status"].replace("_"," "))
    reason=escape(data["reason"])
    changed=100*data["changed_fraction"]
    html=f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>PixelGuard AI | Visual evidence</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#f4f5f8;color:#172033;font:16px system-ui}}
main{{max-width:1100px;margin:auto;padding:28px}}header{{border-bottom:1px solid #ccd3df;padding-bottom:20px}}
small{{color:#52617a}}h1{{font-size:32px;margin:8px 0}}h2{{font-size:19px}}
.metrics,.images{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(260px,100%),1fr));gap:16px;margin:20px 0}}
article{{background:white;border:1px solid #dbe1ea;border-radius:12px;padding:18px}}img{{width:100%;height:auto;border:1px solid #dbe1ea;image-rendering:auto}}
strong{{font-size:22px;display:block;margin-top:8px}}table{{width:100%;border-collapse:collapse;text-align:left}}th,td{{padding:12px;border-bottom:1px solid #e1e5ec}}p{{line-height:1.55}}
</style></head><body><main><header><small>PIXELGUARD / LOCAL RESEARCH PROTOTYPE</small>
<h1>Visual regression evidence</h1><p>{reason}</p></header>
<section class="metrics"><article><small>Decision</small><strong>{status}</strong></article>
<article><small>Changed pixels</small><strong>{changed:.2f}%</strong></article>
<article><small>Change regions</small><strong>{len(data["regions"])}</strong></article></section>
<section class="images"><article><h2>Reference</h2><img alt="Reference screenshot" src="{uri(before)}"></article>
<article><h2>Current frame</h2><img alt="Current screenshot" src="{uri(after)}"></article>
<article><h2>Localized differences</h2><img alt="Screenshot with changed regions outlined" src="{uri(annotated)}"></article></section>
<article><h2>Geometry evidence</h2><table><thead><tr><th>Finding</th><th>Elements</th><th>Score</th></tr></thead><tbody>{rows}</tbody></table>
<p><small>Scores describe geometric severity, not probability. Red boxes mark changed pixels, not necessarily defects. This report is not a causal diagnosis or accessibility certification.</small></p></article></main></body></html>"""
    output=folder/"report.html"
    output.write_text(html,encoding="utf-8")
    return output


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",nargs="?",default="artifacts/browser")
    args=p.parse_args()
    print(render(args.folder))


if __name__=="__main__":
    main()
