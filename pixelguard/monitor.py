"""Controlled browser replay demonstrating temporal decisions, not a production monitor."""
import argparse
import json
from time import perf_counter
from .browser import capture
from .decision import analyze
from .temporal import Persistence


def replay(template=0):
    from playwright.sync_api import sync_playwright
    # One fixed fault identity: overlap between first and second.
    cases=["unchanged","overlap","unchanged","overlap","overlap","overlap","unchanged"]
    persistence=Persistence(window=3,required=2)
    with sync_playwright() as p:
        browser=p.chromium.launch()
        try:
            page=browser.new_page(viewport={"width":320,"height":200},device_scale_factor=1)
            before,prior=capture(page,template,"unchanged")
            for index,case in enumerate(cases):
                t=perf_counter()
                image,current=capture(page,template,case)
                report=analyze(before,image,prior,current)
                yield {"frame":index,"injected_case":case,"status":report.status,
                       "temporal_status":persistence.update(report.status),
                       "capture_and_analysis_ms":(perf_counter()-t)*1000}
        finally:
            browser.close()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--template",type=int,default=0)
    args=p.parse_args()
    for record in replay(args.template):
        print(json.dumps(record),flush=True)


if __name__=="__main__":
    main()
