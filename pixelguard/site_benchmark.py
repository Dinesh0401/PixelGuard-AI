"""Controlled benchmark with explicit paint-only positive and benign changes."""
import argparse
from dataclasses import asdict
from io import BytesIO
import json
from pathlib import Path
from time import perf_counter
from PIL import Image
from .site_fixtures import FAMILIES, CASES, POSITIVE, html
from .browser_evidence import extract,new_evidence
from .geometry import Box,Element,inspect,regressions
from .vision import change_mask,regions
from .metrics import Observation,summarize


def capture(page,family,case):
    page.set_content(html(family,case),wait_until="load")
    page.evaluate("document.fonts.ready")
    evidence,unknown=extract(page)
    elements=[Element(key,Box(**page.locator("#"+key).bounding_box()),"buttons")
              for key in ("first","second")]
    with Image.open(BytesIO(page.screenshot(animations="disabled",scale="css"))) as im:
        image=im.convert("RGB")
    return image,evidence,unknown,elements


def run(output):
    from playwright.sync_api import sync_playwright
    rows=[]
    with sync_playwright() as p:
        browser=p.chromium.launch()
        try:
            for width in (480,800):
                page=browser.new_page(viewport={"width":width,"height":420},device_scale_factor=1)
                for family in FAMILIES:
                    a,e0,u0,g0=capture(page,family,"clean")
                    for case in CASES:
                        start=perf_counter()
                        b,e1,u1,g1=capture(page,family,case)
                        mask=change_mask(a,b)
                        pixel=bool(regions(mask))
                        viewport=Box(0,0,*b.size)
                        geom=regressions(inspect(g0,viewport),inspect(g1,viewport))
                        semantic=new_evidence(e0,e1)
                        dom=bool(geom or semantic)
                        # Unexplained paint changes remain review rather than being accepted.
                        fused=True if dom and pixel else None if (dom or pixel or u0 or u1) else False
                        rows.append({"family":family,"width":width,"case":case,
                                     "truth":case in POSITIVE,"pixel":pixel,"dom":dom,"fusion":fused,
                                     "changed_fraction":float(mask.mean()),
                                     "geometry":[asdict(g) for g in geom],
                                     "evidence":[asdict(e) for e in semantic],
                                     "unknown":u1,"capture_and_analysis_ms":(perf_counter()-start)*1000})
                page.close()
        finally:
            browser.close()
    metrics={method:summarize(Observation(r["truth"],r[method],r["capture_and_analysis_ms"]) for r in rows)
             for method in ("pixel","dom","fusion")}
    result={"dataset":"authored controlled browser fixtures","samples":len(rows),
            "timing_scope":"shared capture and all methods, not per-model latency",
            "metrics":metrics,"rows":rows}
    output=Path(output)
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(result,indent=2),encoding="utf-8")
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",default="artifacts/site-benchmark.json")
    a=p.parse_args()
    r=run(a.output)
    print(json.dumps({k:v for k,v in r.items() if k!="rows"},indent=2))


if __name__=="__main__":
    main()
