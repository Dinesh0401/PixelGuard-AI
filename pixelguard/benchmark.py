"""Deterministic synthetic sanity benchmark; no real-world accuracy claim."""
import argparse
from collections import Counter
import json
from time import perf_counter
from .fixtures import CASES, scene
from .vision import change_mask, regions
from .geometry import Box, inspect, regressions
from .decision import analyze


def evaluate(start=100, count=20):
    if start < 0 or count < 1:
        raise ValueError("invalid template range")
    stats = {name:Counter() for name in ("pixel","geometry","fusion")}
    elapsed = []
    for template in range(start,start+count):
        before, prior = scene(template,"unchanged")
        for case in CASES:
            after, current = scene(template,case)
            truth = case in ("overlap","offscreen")
            pixel = bool(regions(change_mask(before,after)))
            viewport = Box(0,0,*after.size)
            geometry = bool(regressions(inspect(prior,viewport),inspect(current,viewport)))
            t = perf_counter()
            report = analyze(before,after,prior,current)
            elapsed.append((perf_counter()-t)*1000)
            predictions = {"pixel":pixel,"geometry":geometry,
                           "fusion":None if report.status=="review" else report.status=="suspected_defect"}
            for name,pred in predictions.items():
                s=stats[name]
                if pred is None:
                    s["review_positive" if truth else "review_negative"]+=1
                else:
                    s["tp" if truth and pred else "fp" if pred else "fn" if truth else "tn"]+=1
    result={}
    for name,s in stats.items():
        tp,fp,fn,tn=(s[k] for k in ("tp","fp","fn","tn"))
        rp,rn=s["review_positive"],s["review_negative"]
        total=tp+fp+fn+tn+rp+rn
        result[name]={k:s[k] for k in ("tp","fp","fn","tn","review_positive","review_negative")}
        result[name].update(coverage=(tp+fp+fn+tn)/total,
                            precision=tp/(tp+fp) if tp+fp else None,
                            recall_including_abstentions=tp/(tp+fn+rp) if tp+fn+rp else None,
                            selective_risk=(fp+fn)/(tp+fp+fn+tn) if tp+fp+fn+tn else None,
                            false_alert_rate=fp/(fp+tn+rn) if fp+tn+rn else None)
    return {"dataset":"synthetic raster sanity check","templates":count,"samples":count*len(CASES),
            "results":result,"fusion_mean_ms":sum(elapsed)/len(elapsed)}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start",type=int,default=100)
    parser.add_argument("--count",type=int,default=20)
    args=parser.parse_args()
    print(json.dumps(evaluate(args.start,args.count),indent=2))


if __name__=="__main__":
    main()
