"""Offline evaluation of independently collected web pairs and opt-in geometry.
No network access; no external HTML execution. Human labels must already exist.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from PIL import Image
from .external import resolve,validate
from .annotation import audit
from .geometry import Box,Element,inspect,regressions
from .vision import change_mask,regions
from .decision import analyze
from .metrics import Observation,summarize


def read_snapshot(root,path,digest,image_size):
    p=resolve(root,path,digest)
    data=json.loads(p.read_text(encoding="utf-8"))
    if data.get("viewport")!=list(image_size) or data.get("dpr")!=1:
        raise ValueError("snapshot viewport/DPR does not match screenshot")
    elements=[]
    for row in data["elements"]:
        flag=row.get("allow_overlap",False)
        if type(flag) is not bool:
            raise ValueError("allow_overlap must be Boolean")
        if not all(isinstance(row[k],str) and row[k] for k in ("key","group")):
            raise ValueError("snapshot keys and groups must be nonempty strings")
        elements.append(Element(row["key"],Box(**row["box"]),row["group"],flag))
    return elements


def compare(a,b,prior,current):
    if a.size!=b.size:
        return {"pixel":None,"geometry":None,"fusion":None}
    pixel=bool(regions(change_mask(a,b)))
    if not prior or not current or {(e.key,e.group,e.allow_overlap) for e in prior}!={(e.key,e.group,e.allow_overlap) for e in current}:
        return {"pixel":pixel,"geometry":None,"fusion":None}
    vp=Box(0,0,*a.size)
    geom=bool(regressions(inspect(prior,vp),inspect(current,vp)))
    # Use the same hardened spatially corroborated decision as the local tool.
    report=analyze(a,b,prior,current)
    fused=True if report.status=="suspected_defect" else None if report.status=="review" else False
    return {"pixel":pixel,"geometry":geom,"fusion":fused}


def run(manifest,annotations,output):
    manifest=Path(manifest)
    annotations=Path(annotations)
    def lines(path):
        return [json.loads(s) for s in path.read_text(encoding="utf-8").splitlines() if s.strip()]
    pairs=validate(lines(manifest))
    review=audit(lines(annotations))
    if not review["ready"]:
        raise ValueError("unresolved reviewer disagreement")
    labels={r["id"]:r["defect"] for r in review["consensus"]}
    test=[r for r in pairs if r["split"]=="test"]
    if set(labels)!={r["id"] for r in test}:
        raise ValueError("annotation IDs must exactly match test pairs")
    results=[]
    for row in test:
        if labels[row["id"]]!=row["defect"]:
            raise ValueError("manifest label differs from adjudicated label")
        paths=[resolve(manifest.parent,row[k],row[k+"_sha256"]) for k in ("before","after")]
        with Image.open(paths[0]) as a,Image.open(paths[1]) as b:
            snapshots=[]
            for k,img in (("before",a),("after",b)):
                name=row.get(k+"_snapshot")
                digest=row.get(k+"_snapshot_sha256")
                if bool(name)!=bool(digest):
                    raise ValueError("snapshot path and digest must both be supplied")
                snapshots.append(read_snapshot(manifest.parent,name,digest,img.size) if name else None)
            preds=compare(a,b,*snapshots)
        results.append({"id":row["id"],"group":row["group"],"truth":row["defect"],**preds})
    metrics={k:summarize(Observation(r["truth"],r[k]) for r in results) for k in ("pixel","geometry","fusion")}
    for m in metrics.values():
        m.pop("p50_ms",None);m.pop("p95_ms",None)
    result={"manifest_sha256":sha256(manifest.read_bytes()).hexdigest(),
            "annotations_sha256":sha256(annotations.read_bytes()).hexdigest(),
            "method_version":"spatial-fusion-v2","samples":len(results),"groups":len({r["group"] for r in results}),
            "annotation_audit":{k:v for k,v in review.items() if k!="consensus"},
            "metrics":metrics,"rows":results}
    path=Path(output);path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(result,indent=2),encoding="utf-8")
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest");p.add_argument("annotations")
    p.add_argument("--output",default="artifacts/web-study.json")
    a=p.parse_args()
    print(json.dumps(run(a.manifest,a.annotations,a.output)["metrics"],indent=2))

if __name__=="__main__":
    main()
