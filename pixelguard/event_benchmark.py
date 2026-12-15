"""Controlled event evaluation; not field measurements."""
import argparse
import json
from pathlib import Path
from .temporal import Persistence


def scenarios():
    # Explicit ground truth for persistent defect events.
    return {
        "clean": ([False]*12,[False]*12),
        "transient": ([False,False,True,False,False,False,True,False,False,False,False,False],[False]*12),
        "persistent": ([False]*4+[True]*8,[False]*4+[True]*8),
        "intermittent": ([False]*4+[True,False,True,True,False,True,True,True],[False]*4+[True]*8),
    }


def evaluate(window=5,required=3):
    rows=[]
    for name,(observed,truth) in scenarios().items():
        filter=Persistence(window,required)
        for index,(seen,actual) in enumerate(zip(observed,truth)):
            status=filter.update("suspected_defect" if seen else "no_detected_regression")
            rows.append({"scenario":name,"frame":index,"truth":actual,"raw":seen,
                         "filtered":status=="persistent_defect","status":status})
    metrics={}
    for method in ("raw","filtered"):
        delays=[]
        events=detected=0
        for name in scenarios():
            frames=[r for r in rows if r["scenario"]==name]
            positives=[r for r in frames if r["truth"]]
            if positives:
                events+=1
                hits=[r for r in positives if r[method]]
                if hits:
                    detected+=1
                    delays.append(hits[0]["frame"]-positives[0]["frame"])
        negatives=[r for r in rows if not r["truth"]]
        metrics[method]={"false_alert_frames":sum(r[method] for r in negatives),
                         "negative_frames":len(negatives),"events":events,"detected_events":detected,
                         "delay_frames":delays}
    return {"dataset":"authored sequences","window":window,"required":required,
            "warmup_frames":sum(r["status"]=="warming_up" for r in rows),
            "metrics":metrics,"rows":rows}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",default="artifacts/events.json")
    a=p.parse_args()
    r=evaluate()
    path=Path(a.output)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(r,indent=2),encoding="utf-8")
    print(json.dumps(r["metrics"],indent=2))


if __name__=="__main__":
    main()
