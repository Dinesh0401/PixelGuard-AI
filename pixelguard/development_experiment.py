"""Development-only experiment: never evaluate previously inspected test groups."""
import argparse
import json
from pathlib import Path
import numpy as np
from .alignment import features
from .scry import DATASET,REVISION
from .splits import partition
from .metrics import Observation,summarize

def run(output):
    from datasets import load_dataset
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.linear_model import LogisticRegression
    data=load_dataset(DATASET,revision=REVISION,split="test",streaming=True)
    # Materialize group metadata first without fitting or extracting test features.
    samples=list(data)
    splits=partition(r["app_slug"] for r in samples)
    rows={k:[] for k in ("train","validation")}
    for sample in samples:
        for split in rows:
            if sample["app_slug"] in splits[split]:
                rows[split].append((features(sample["image_a"],sample["image_b"]),sample["n_issues"]>0,sample["id"]))
    def arrays(name):
        x,y,ids=zip(*rows[name])
        return np.stack(x),np.array(y,dtype=bool),ids
    x,y,_=arrays("train")
    v,t,ids=arrays("validation")
    results={}
    predictions=[]
    for name,columns,weights in (("unaligned",list(range(5)),None),
                                 ("unaligned_balanced",list(range(5)),"balanced"),
                                 ("aligned_balanced",list(range(15)),"balanced")):
        model=make_pipeline(StandardScaler(),LogisticRegression(C=1.0,class_weight=weights,random_state=42,max_iter=1000))
        model.fit(x[:,columns],y)
        p=model.predict_proba(v[:,columns])[:,1]
        m=summarize(Observation(bool(a),bool(b>=.5)) for a,b in zip(t,p))
        for key in ("p50_ms","p95_ms"):
            m.pop(key,None)
        results[name]=m
        predictions.extend({"id":i,"method":name,"truth":bool(a),"p":float(b)} for i,a,b in zip(ids,t,p))
    result={"dataset":DATASET,"revision":REVISION,"scope":"development validation only; no test evaluation",
            "train_groups":len(splits["train"]),"validation_groups":len(splits["validation"]),
            "train_positive":int(y.sum()),"train_negative":int((~y).sum()),
            "validation_positive":int(t.sum()),"validation_negative":int((~t).sum()),
            "metrics":results,"predictions":predictions}
    path=Path(output);path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(result,indent=2),encoding="utf-8")
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",default="artifacts/development.json")
    a=p.parse_args()
    r=run(a.output)
    print(json.dumps({k:v for k,v in r.items() if k!="predictions"},indent=2))

if __name__=="__main__":
    main()
