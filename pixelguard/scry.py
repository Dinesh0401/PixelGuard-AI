"""External mobile domain-shift baseline, not the upstream localization leaderboard.
Requires optional datasets dependency; downloads only the pinned public dataset.
"""
import argparse
from collections import defaultdict
import json
from pathlib import Path
from time import perf_counter
import numpy as np
from PIL import Image
from .metrics import Observation,summarize
from .vision import change_mask

DATASET="Scrymore/scry-design-diff-eval"
REVISION="b97d030c3ed977a9cdcc1d749f844a42f0213377"
METHODS=("native_pixel","normalized_pixel")


def predict(a,b):
    # Native mismatched sizes are unsupported. Normalization is a separate,
    # preregistered baseline that may distort aspect ratios and obscure defects.
    native=bool(change_mask(a,b).mean()>=0.001) if a.size==b.size else None
    a=a.convert("RGB").resize((160,320),Image.Resampling.BILINEAR)
    b=b.convert("RGB").resize((160,320),Image.Resampling.BILINEAR)
    return {"native_pixel":native,"normalized_pixel":bool(change_mask(a,b).mean()>=0.001)}


def bootstrap(rows,method,seed=42,repeats=1000):
    groups=defaultdict(list)
    for r in rows:
        groups[r["group"]].append(r)
    keys=sorted(groups)
    if len(keys)<2:
        return None
    rng=np.random.default_rng(seed)
    result=defaultdict(list)
    for _ in range(repeats):
        sample=[r for k in rng.choice(keys,size=len(keys),replace=True) for r in groups[k]]
        m=summarize(Observation(r["truth"],r[method]) for r in sample)
        for k in ("recall","precision","false_alert_rate","coverage"):
            if m[k] is not None:
                result[k].append(m[k])
    return {k:{"95_percentile_interval":[float(x) for x in np.quantile(v,[.025,.975])],
               "defined_replicates":len(v)} for k,v in result.items()}


def run(output):
    from datasets import load_dataset
    data=load_dataset(DATASET,revision=REVISION,split="test",streaming=True)
    rows=[]
    ids=set()
    for sample in data:
        key=sample["id"]
        if key in ids:
            raise ValueError("duplicate upstream sample")
        ids.add(key)
        start=perf_counter()
        a,b=sample["image_a"],sample["image_b"]
        preds=predict(a,b)
        rows.append({"id":key,"group":sample["app_slug"],"truth":sample["n_issues"]>0,
                     "before_size":a.size,"after_size":b.size,**preds,
                     "analysis_ms":(perf_counter()-start)*1000})
    if len(rows)!=311 or len({r["group"] for r in rows})!=52:
        raise ValueError("unexpected pinned dataset composition")
    results={m:{"metrics":summarize(Observation(r["truth"],r[m],r["analysis_ms"]) for r in rows),
                "cluster_bootstrap":bootstrap(rows,m)} for m in METHODS}
    result={"dataset":DATASET,"revision":REVISION,"license":"CC-BY-4.0",
            "credit":"Scrymore, Scry Design Diff Eval",
            "samples":len(rows),"groups":52,"timing_scope":"combined image processing, excludes download",
            "results":results,"rows":rows}
    out=Path(output)
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,indent=2),encoding="utf-8")
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",default="artifacts/scry.json")
    a=p.parse_args()
    r=run(a.output)
    print(json.dumps({k:v for k,v in r.items() if k!="rows"},indent=2))


if __name__=="__main__":
    main()
