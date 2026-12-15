"""Optional local HTML browser experiment. No external page navigation."""
import argparse
from dataclasses import asdict
from io import BytesIO
import json
from pathlib import Path
from PIL import Image
from .geometry import Box, Element
from .decision import analyze
from .fixtures import CASES


def html(template, case):
    if template < 0 or case not in CASES:
        raise ValueError("invalid scenario")
    x=20+template%31
    y=45+template%19
    second_x,second_y=175+template%31,y
    if case=="overlap":
        second_x,second_y=x+65,y+10
    if case=="offscreen":
        second_x=280
    color="#be468c" if case=="color_change" else "#2d965a"
    return f"""<!doctype html><html><head><meta charset="utf-8">
<style>
* {{box-sizing:border-box}} body {{margin:0;background:#f5f5f5;overflow:hidden;font:14px sans-serif}}
header {{height:26px;background:#242e43;color:white;padding:4px}}
button {{position:absolute;height:35px;border:0;color:white}}
#first {{left:{x}px;top:{y}px;width:105px;background:#217eb4}}
#second {{left:{second_x}px;top:{second_y}px;width:100px;background:{color}}}
</style></head><body><header>Checkout demo</header>
<button id="first">Continue</button><button id="second">Save</button></body></html>"""


def capture(page, template, case):
    page.set_content(html(template,case),wait_until="load")
    page.evaluate("document.fonts.ready")
    elements=[]
    for key in ("first","second"):
        locator=page.locator("#"+key)
        rect=locator.bounding_box()
        if rect is None:
            raise RuntimeError("fixture element not visible")
        elements.append(Element(key,Box(**rect),"controls"))
    png=page.screenshot(animations="disabled",scale="css")
    with Image.open(BytesIO(png)) as img:
        return img.convert("RGB"),elements


def run(template, case, output):
    from playwright.sync_api import sync_playwright
    output=Path(output)
    output.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as p:
        browser=p.chromium.launch()
        try:
            page=browser.new_page(viewport={"width":320,"height":200},device_scale_factor=1)
            before,prior=capture(page,template,"unchanged")
            after,current=capture(page,template,case)
        finally:
            browser.close()
    before.save(output/"before.png")
    after.save(output/"after.png")
    report=analyze(before,after,prior,current)
    for name,data in (("before-elements",[asdict(e) for e in prior]),
                      ("after-elements",[asdict(e) for e in current]),
                      ("report",asdict(report))):
        (output/(name+".json")).write_text(json.dumps(data,indent=2),encoding="utf-8")
    return asdict(report)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--template",type=int,default=0)
    parser.add_argument("--case",choices=CASES,default="overlap")
    parser.add_argument("--output",default="artifacts/browser")
    args=parser.parse_args()
    print(json.dumps(run(args.template,args.case,args.output),indent=2))


if __name__=="__main__":
    main()
