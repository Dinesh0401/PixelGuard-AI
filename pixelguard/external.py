"""Evaluate locally supplied human-reviewed pairs without running external HTML."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter
from PIL import Image
from .vision import change_mask,regions
from .metrics import Observation,summarize


def resolve(root,name,digest):
    path=(root/name).resolve()
    if not path.is_relative_to(root.resolve()) or not path.is_file():
        raise ValueError("image outside dataset or missing")
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError("image hash mismatch")
    return path


def validate(rows):
    ids=set()
    groups={}
    hashes={}
    for r in rows:
        if not r["id"] or r["id"] in ids or not r["group"]:
            raise ValueError("unique IDs and nonempty groups required")
        ids.add(r["id"])
        split=r["split"]
        if split not in ("train","calibration","test") or type(r["defect"]) is not bool:
            raise ValueError("invalid split or label")
        if not r.get("source") or not r.get("license"):
            raise ValueError("source and license required")
        if groups.setdefault(r["group"],split)!=split:
            raise ValueError("group leakage")
        for h in (r["before_sha256"],r["after_sha256"]):
            if len(h)!=64 or any(c not in "0123456789abcdef" for c in h):
                raise ValueError("invalid SHA256")
            if hashes.setdefault(h,split)!=split:
                raise ValueError("image leakage")
    return rows


def run(manifest,output):
    manifest=Path(manifest)
    rows=validate([json.loads(l) for l in manifest.read_text(encoding="utf-8").splitlines() if l.strip()])
    observations=[]
    details=[]
    for r in rows:
        if r["split"]!="test":
            continue
        paths=[resolve(manifest.parent,r[k],r[k+"_sha256"]) for k in ("before","after")]
        t=perf_counter()
        with Image.open(paths[0]) as a,Image.open(paths[1]) as b:
            # Different dimensions are explicitly unsupported, not silently dropped.
            pred=bool(regions(change_mask(a,b))) if a.size==b.size else None
        ms=(perf_counter()-t)*1000
        observations.append(Observation(r["defect"],pred,ms))
        details.append({"id":r["id"],"group":r["group"],"truth":r["defect"],"prediction":pred})
    result={"dataset_manifest_sha256":sha256(manifest.read_bytes()).hexdigest(),
            "method":"frozen pixel-only baseline","metrics":summarize(observations),"rows":details}
    out=Path(output)
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,indent=2),encoding="utf-8")
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest")
    p.add_argument("--output",default="artifacts/external.json")
    a=p.parse_args()
    print(json.dumps(run(a.manifest,a.output)["metrics"],indent=2))


if __name__=="__main__":
    main()
