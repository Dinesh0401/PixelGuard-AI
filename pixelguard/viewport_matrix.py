"""Run a local comparison matrix and emit an auditable aggregate report."""
import argparse
from html import escape
import json
from pathlib import Path
from .local_site import compare_files,validate_config

def validate_viewports(viewports,config):
    if not isinstance(viewports,list) or not 1<=len(viewports)<=8:
        raise ValueError("specify 1 to 8 viewports")
    seen=set()
    for v in viewports:
        if not isinstance(v,dict):
            raise ValueError("viewport must be an object")
        w,h=validate_config({**config,**v})[:2]
        if (w,h) in seen:
            raise ValueError("duplicate viewport")
        if set(v)!={"width","height"}:
            raise ValueError("viewport overrides may contain only width and height")
        seen.add((w,h))
    return viewports

def aggregate(rows):
    if not rows:
        raise ValueError("no viewport results")
    statuses=[r["status"] for r in rows]
    allowed={"suspected_defect","review","no_detected_regression"}
    if not set(statuses)<=allowed:
        raise ValueError("unknown status")
    return "suspected_defect" if "suspected_defect" in statuses else "review" if "review" in statuses else "no_detected_regression"

def run(before,after,config,viewports,output,engines=("chromium",)):
    viewports=validate_viewports(viewports,config)
    if not engines or len(set(engines))!=len(engines) or not set(engines)<={"chromium","firefox","webkit"}:
        raise ValueError("specify unique supported browser engines")
    root=Path(output)
    # Never leave stale reports in an existing matrix directory.
    root.mkdir(parents=True,exist_ok=False)
    rows=[]
    for engine in engines:
      for v in viewports:
        key=f'{v["width"]}x{v["height"]}' if len(engines)==1 else f'{engine}-{v["width"]}x{v["height"]}'
        report=compare_files(before,after,{**config,**v},root/key,engine=engine)
        rows.append({"engine":engine,"viewport":v,"status":report["status"],"reason":report["reason"],
                     "changed_fraction":report["changed_fraction"],
                     "capture_and_analysis_ms":report["capture_and_analysis_ms"],
                     "report":key+"/report.html","provenance":report["capture_provenance"]})
    result={"status":aggregate(rows),"viewports":rows}
    (root/"matrix.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    table="".join(f'<tr><td>{escape(r["engine"])}</td><td>{r["viewport"]["width"]} × {r["viewport"]["height"]}</td><td>{escape(r["status"])}</td><td>{100*r["changed_fraction"]:.2f}%</td><td><a href="{r["report"]}">Evidence report</a></td></tr>' for r in rows)
    (root/"index.html").write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><title>PixelGuard responsive matrix</title><h1>Responsive regression matrix</h1><p>Aggregate decision: {escape(result["status"])}</p><table border="1" cellpadding="8"><thead><tr><th>Engine</th><th>Viewport</th><th>Decision</th><th>Changed pixels</th><th>Report</th></tr></thead><tbody>{table}</tbody></table><p>Controlled viewport checks are not a guarantee of correctness.</p></html>',encoding="utf-8")
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("before","after","config","viewports"):
        p.add_argument(name)
    p.add_argument("--output",default="artifacts/viewport-matrix")
    p.add_argument("--gate",action="store_true")
    p.add_argument("--engines",nargs="+",choices=("chromium","firefox","webkit"),default=["chromium"])
    a=p.parse_args()
    result=run(a.before,a.after,json.loads(Path(a.config).read_text()),json.loads(Path(a.viewports).read_text()),a.output,engines=a.engines)
    print(json.dumps(result,indent=2))
    if a.gate and result["status"]!="no_detected_regression":
        raise SystemExit(2)

if __name__=="__main__":
    main()
