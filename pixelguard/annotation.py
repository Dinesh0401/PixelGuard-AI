"""Offline annotation audit; never synthesize human judgments."""
import argparse
from collections import Counter
import json
from pathlib import Path


def audit(rows):
    rows=list(rows)
    if not rows:
        raise ValueError("no annotations")
    seen=set()
    table=Counter()
    consensus=[]
    unresolved=[]
    for r in rows:
        key=r["id"]
        if not key or key in seen:
            raise ValueError("duplicate or empty pair ID")
        seen.add(key)
        a,b=r["reviewer_a"],r["reviewer_b"]
        if type(a) is not bool or type(b) is not bool:
            raise ValueError("both independent labels must be Boolean")
        table[a,b]+=1
        if a==b:
            label=a
        else:
            label=r.get("adjudicated")
            if type(label) is not bool:
                unresolved.append(key)
                continue
            if not r.get("adjudication_reason"):
                raise ValueError("adjudication requires reason")
        consensus.append({"id":key,"defect":label})
    n=len(rows)
    observed=(table[True,True]+table[False,False])/n
    pa=sum(table[True,b] for b in (True,False))/n
    pb=sum(table[a,True] for a in (True,False))/n
    expected=pa*pb+(1-pa)*(1-pb)
    kappa=(observed-expected)/(1-expected) if expected!=1 else None
    return {"pairs":n,"observed_agreement":observed,"cohen_kappa":kappa,
            "disagreements":table[True,False]+table[False,True],
            "unresolved":unresolved,"ready":not unresolved,
            "consensus":consensus}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("annotations")
    p.add_argument("--output",default="artifacts/annotation-audit.json")
    a=p.parse_args()
    rows=[json.loads(l) for l in Path(a.annotations).read_text(encoding="utf-8").splitlines() if l.strip()]
    result=audit(rows)
    out=Path(a.output)
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k!="consensus"},indent=2))
    if not result["ready"]:
        raise SystemExit(2)


if __name__=="__main__":
    main()
