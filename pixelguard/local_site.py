"""Compare two trusted, self-contained local HTML builds in isolated Chromium contexts.

Network access, service workers and external resources are blocked. Use only HTML
you own or trust; this is not an untrusted-code execution sandbox.
"""
import argparse
from dataclasses import asdict
from io import BytesIO
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter
from PIL import Image
from .geometry import Box, Element
from .decision import analyze


def capture(browser, html, width, height, selectors):
    context = browser.new_context(viewport={"width": width, "height": height},
                                  device_scale_factor=1, service_workers="block",
                                  accept_downloads=False)
    blocked = []
    try:
        def block(route):
            # Do not retain URLs: query strings can carry credentials.
            blocked.append(route.request.resource_type)
            route.abort()
        context.route("**/*", block)
        page = context.new_page()
        page.set_default_timeout(5000)
        page.set_content(html, wait_until="load", timeout=10000)
        page.evaluate("document.fonts.ready")
        elements = []
        for item in selectors:
            loc = page.locator(item["selector"])
            if loc.count() != 1 or not loc.is_visible():
                continue
            rect = loc.bounding_box()
            if rect is not None and rect["width"] > 0 and rect["height"] > 0:
                elements.append(Element(item["key"], Box(**rect), item["group"],
                                        item.get("allow_overlap", False)))
        with Image.open(BytesIO(page.screenshot(animations="disabled", scale="css",
                                                 timeout=10000))) as img:
            return img.convert("RGB"), elements, blocked
    finally:
        context.close()


def validate_config(config):
    w,h=config["width"],config["height"]
    if type(w) is not int or type(h) is not int or not (64<=w<=1920 and 64<=h<=1080):
        raise ValueError("viewport must be 64–1920 by 64–1080 CSS pixels")
    items=config["elements"]
    if not items or len(items)>100:
        raise ValueError("specify 1–100 explicitly comparable elements")
    keys=set()
    for item in items:
        if not all(isinstance(item[k],str) and item[k] for k in ("key","group","selector")):
            raise ValueError("nonempty keys, groups and selectors required")
        if type(item.get("allow_overlap", False)) is not bool:
            raise ValueError("allow_overlap must be Boolean")
        if item["key"] in keys:
            raise ValueError("duplicate key")
        keys.add(item["key"])
    return w,h,items


def compare_files(before,after,config,output,engine="chromium"):
    from playwright.sync_api import sync_playwright
    from .report import render
    if engine not in ("chromium","firefox","webkit"):
        raise ValueError("unsupported browser engine")
    w,h,items=validate_config(config)
    sources=[Path(p).read_text(encoding="utf-8") for p in (before,after)]
    if any(len(s)>2_000_000 for s in sources):
        raise ValueError("HTML exceeds 2 million character limit")
    t=perf_counter()
    with sync_playwright() as p:
        browser=getattr(p,engine).launch()
        try:
            browser_version=browser.version
            a,prior,blocked_before=capture(browser,sources[0],w,h,items)
            b,current,blocked_after=capture(browser,sources[1],w,h,items)
        finally:
            browser.close()
    complete=len(prior)==len(current)==len(items)
    blocked=bool(blocked_before or blocked_after)
    report=analyze(a,b,prior if complete and not blocked else None,current if complete and not blocked else None)
    result=asdict(report)
    if blocked:
        result["reason"]="External resource request blocked; render may be incomplete; review required"
    elif not complete:
        result["reason"]="Configured element missing, ambiguous or hidden; review required"
    result["blocked_requests_before"]=len(blocked_before)
    result["blocked_requests_after"]=len(blocked_after)
    result["capture_and_analysis_ms"]=(perf_counter()-t)*1000
    result["missing_before"]=sorted({i["key"] for i in items}-{e.key for e in prior})
    result["missing_after"]=sorted({i["key"] for i in items}-{e.key for e in current})
    out=Path(output)
    out.mkdir(parents=True,exist_ok=True)
    a.save(out/"before.png")
    b.save(out/"after.png")
    # Snapshot sidecars are valid only for complete, unblocked comparisons.
    for name,elements in (("before",prior),("after",current)):
        path=out/(name+"-snapshot.json")
        if complete and not blocked:
            path.write_text(json.dumps({"viewport":[w,h],"dpr":1,
                "elements":[asdict(e) for e in elements]},indent=2),encoding="utf-8")
        else:
            path.unlink(missing_ok=True)
    result["capture_provenance"]={"browser":engine,"browser_version":browser_version,
        "viewport":[w,h],"dpr":1,"source_sha256":[sha256(s.encode("utf-8")).hexdigest() for s in sources],
        "config_sha256":sha256(json.dumps(config,sort_keys=True,separators=(",",":")).encode()).hexdigest(),
        "files":{p.name:sha256(p.read_bytes()).hexdigest() for p in
                 (out/"before.png",out/"after.png",out/"before-snapshot.json",out/"after-snapshot.json") if p.is_file()}}
    (out/"report.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    render(out)
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("before");p.add_argument("after");p.add_argument("config")
    p.add_argument("--output",default="artifacts/local-site")
    p.add_argument("--gate",action="store_true",help="exit 2 on suspected defect or review")
    p.add_argument("--engine",choices=("chromium","firefox","webkit"),default="chromium")
    a=p.parse_args()
    r=compare_files(a.before,a.after,json.loads(Path(a.config).read_text(encoding="utf-8")),a.output,engine=a.engine)
    print(json.dumps(r,indent=2))
    if a.gate and r["status"]!="no_detected_regression":
        raise SystemExit(2)

if __name__=="__main__":
    main()
