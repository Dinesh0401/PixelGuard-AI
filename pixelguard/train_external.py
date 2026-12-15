"""Exploratory group-held-out Scry experiment; upstream test was previously inspected."""
import argparse
import json
import random
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader
from .siamese import Siamese,preprocess
from .scry import DATASET,REVISION,bootstrap,predict
from .splits import partition,group_calibrate
from .calibration import decide,predict_set
from .metrics import Observation,summarize


def train(output,epochs=8,seed=42,alpha=.2):
    from datasets import load_dataset
    if epochs<1:
        raise ValueError("epochs must be positive")
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.set_num_threads(min(4,torch.get_num_threads()))
    data=load_dataset(DATASET,revision=REVISION,split="test",streaming=True)
    rows=[]
    for r in data:
        a,b=r["image_a"],r["image_b"]
        rows.append({"id":r["id"],"group":r["app_slug"],"truth":r["n_issues"]>0,
                     "a":preprocess(a),"b":preprocess(b),**predict(a,b)})
    if len(rows)!=311 or len({r["id"] for r in rows})!=311 or len({r["group"] for r in rows})!=52:
        raise ValueError("unexpected dataset composition")
    split=partition((r["group"] for r in rows),seed)
    subsets={k:[r for r in rows if r["group"] in ids] for k,ids in split.items()}
    def loader(name,shuffle=False):
        batch_rows=[{k:r[k] for k in ("a","b","id","group","truth")} for r in subsets[name]]
        return DataLoader(batch_rows,batch_size=16,shuffle=shuffle,
                          generator=torch.Generator().manual_seed(seed))
    device=torch.device("cuda" if torch.cuda.is_available() else "cpu")
    net=Siamese().to(device)
    opt=torch.optim.AdamW(net.parameters(),lr=.001)
    loss_fn=nn.BCEWithLogitsLoss()
    def evaluate(name):
        net.eval()
        out=[]
        loss=0.
        with torch.no_grad():
            for batch in loader(name):
                y=batch["truth"].float().to(device)
                logits=net(batch["a"].to(device),batch["b"].to(device))
                loss+=float(nn.functional.binary_cross_entropy_with_logits(logits,y,reduction="sum"))
                for key,group,truth,p in zip(batch["id"],batch["group"],batch["truth"].tolist(),logits.sigmoid().cpu().tolist()):
                    out.append({"id":key,"group":group,"truth":bool(truth),"p":p})
        return loss/len(out),out
    history=[]
    best_loss=float("inf")
    for epoch in range(epochs):
        net.train()
        for batch in loader("train",True):
            opt.zero_grad()
            loss=loss_fn(net(batch["a"].to(device),batch["b"].to(device)),batch["truth"].float().to(device))
            loss.backward()
            opt.step()
        val,_=evaluate("validation")
        history.append({"epoch":epoch+1,"validation_loss":val})
        if val<best_loss:
            best_loss=val
            best={k:v.detach().cpu().clone() for k,v in net.state_dict().items()}
    net.load_state_dict(best)
    _,cal=evaluate("calibration")
    q=group_calibrate(((r["group"],r["p"],r["truth"]) for r in cal),alpha)
    _,test=evaluate("test")
    base={r["id"]:r for r in subsets["test"]}
    for r in test:
        r.update({k:base[r["id"]][k] for k in ("native_pixel","normalized_pixel")})
        r["siamese"]=r["p"]>=.5
        r["selective"]=decide(r["p"],q)
        r["set_contains_truth"]=r["truth"] in predict_set(r["p"],q)
    # Constant positive baseline makes class-imbalance failure visible.
    for r in test:
        r["always_positive"]=True
    methods=("native_pixel","normalized_pixel","always_positive","siamese","selective")
    result={"dataset":DATASET,"revision":REVISION,"exploratory":True,"seed":seed,
            "device":str(device),"torch_version":torch.__version__,"epochs":epochs,
            "groups":split,"counts":{k:len(v) for k,v in subsets.items()},
            "history":history,"alpha":alpha,"group_calibration_q":q,
            "set_coverage":sum(r["set_contains_truth"] for r in test)/len(test),
            "complete_group_coverage":sum(all(r["set_contains_truth"] for r in test if r["group"]==g) for g in split["test"])/len(split["test"]),
            "metrics":{m:summarize(Observation(r["truth"],r[m]) for r in test) for m in methods},
            "bootstrap":{m:bootstrap(test,m,repeats=500) for m in methods},
            "rows":test}
    # No timing data were measured in this experiment.
    for m in result["metrics"].values():
        m.pop("p50_ms",None)
        m.pop("p95_ms",None)
    out=Path(output)
    out.mkdir(parents=True,exist_ok=True)
    torch.save(best,out/"weights.pt")
    (out/"metrics.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",default="artifacts/siamese")
    p.add_argument("--epochs",type=int,default=8)
    a=p.parse_args()
    r=train(a.output,a.epochs)
    print(json.dumps({k:v for k,v in r.items() if k not in ("rows","groups","bootstrap")},indent=2))


if __name__=="__main__":
    main()
