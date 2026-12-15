"""Offline data handoff; no inferred or generated human labels."""
import argparse
import json
import re
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile, ZIP_DEFLATED
from .external import resolve, validate
from .annotation import audit

def read_rows(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]

def write_rows(path,rows):
    Path(path).write_text("".join(json.dumps(r,sort_keys=True)+"\n" for r in rows),encoding="utf-8")

def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def collect(capture, destination, *, pair_id, group, source, license, revision, expected_change):
    """Copy only image and geometry evidence; predictions never enter the bundle."""
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,100}",pair_id):
        raise ValueError("pair ID must be a simple identifier")
    if not all(isinstance(v,str) and v.strip() for v in (group,source,license,revision,expected_change)):
        raise ValueError("independent provenance and expected change are required")
    capture=Path(capture)
    destination=Path(destination)
    report=json.loads((capture/"report.json").read_text(encoding="utf-8"))
    hashes=report["capture_provenance"]["files"]
    names=("before.png","after.png","before-snapshot.json","after-snapshot.json")
    # A valid image-only pair can still be collected when geometry is incomplete.
    selected=[name for name in names if name in hashes]
    if not all(n in selected for n in names[:2]) or ((names[2] in selected)!=(names[3] in selected)):
        raise ValueError("incomplete capture evidence")
    files={name:resolve(capture,name,hashes[name]) for name in selected}
    target=destination/"pairs"/pair_id
    target.mkdir(parents=True,exist_ok=False)
    row={"id":pair_id,"group":group,"source":source,"license":license,"revision":revision,
         "expected_change":expected_change,"split":"test"}
    for name,path in files.items():
        dest=target/name
        dest.write_bytes(path.read_bytes())
        key={"before.png":"before","after.png":"after","before-snapshot.json":"before_snapshot","after-snapshot.json":"after_snapshot"}[name]
        row[key]=dest.relative_to(destination).as_posix()
        row[key+"_sha256"]=digest(dest)
    write_rows(target/"pair.jsonl",[row])
    return row

def prepare(root):
    root=Path(root)
    rows=[]
    for path in sorted((root/"pairs").glob("*/pair.jsonl")):
        rows.extend(read_rows(path))
    if not rows:
        raise ValueError("no collected pairs")
    if len({r["id"] for r in rows})!=len(rows):
        raise ValueError("duplicate pair ID")
    for r in rows:
        for key in ("before","after","before_snapshot","after_snapshot"):
            if key in r:
                resolve(root,r[key],r[key+"_sha256"])
    # Reviewer-facing files contain no model predictions, geometry scores or labels.
    public=[{k:r[k] for k in ("id","before","after","expected_change")} for r in rows]
    path=root/"review_packets"
    path.mkdir(exist_ok=False)
    for role in ("a","b"):
        template=path/f"reviewer_{role}.jsonl"
        write_rows(template,[{**r,"defect":None} for r in public])
        # Separate archives prevent accidental disclosure of model evidence.
        with ZipFile(path/f"reviewer_{role}.zip","x",compression=ZIP_DEFLATED) as packet:
            packet.write(template,"labels.jsonl")
            for row in public:
                for key in ("before","after"):
                    packet.write(root/row[key],row[key])
    write_rows(root/"unlabeled.jsonl",rows)
    return len(rows)

def finalize(root, reviewer_a, reviewer_b, adjudications=None):
    root=Path(root)
    if any((root/name).exists() for name in ("manifest.jsonl","annotations.jsonl")):
        raise ValueError("finalized study already exists; use a new study directory")
    rows=read_rows(root/"unlabeled.jsonl")
    ids={r["id"] for r in rows}
    def labels(path):
        entries=read_rows(path)
        result={}
        for entry in entries:
            key=entry["id"]
            if key in result or type(entry["defect"]) is not bool:
                raise ValueError("unique completed Boolean reviewer labels required")
            result[key]=entry["defect"]
        if set(result)!=ids:
            raise ValueError("reviewer IDs must exactly match collected pairs")
        return result
    if Path(reviewer_a).resolve()==Path(reviewer_b).resolve():
        raise ValueError("two separate reviewer files required")
    a,b=labels(reviewer_a),labels(reviewer_b)
    decisions={}
    for row in read_rows(adjudications) if adjudications else []:
        key=row["id"]
        if key not in ids or key in decisions or a[key]==b[key]:
            raise ValueError("adjudications must match distinct disagreements")
        decisions[key]=row
    annotations=[]
    for key in sorted(ids):
        row={"id":key,"reviewer_a":a[key],"reviewer_b":b[key]}
        if key in decisions:
            row.update(adjudicated=decisions[key].get("defect"),
                       adjudication_reason=decisions[key].get("reason"))
        annotations.append(row)
    summary=audit(annotations)
    if not summary["ready"]:
        raise ValueError("unresolved reviewer disagreements: "+", ".join(summary["unresolved"]))
    consensus={r["id"]:r["defect"] for r in summary["consensus"]}
    manifest=validate([{**r,"defect":consensus[r["id"]]} for r in rows])
    for r in manifest:
        for key in ("before","after","before_snapshot","after_snapshot"):
            if key in r:
                resolve(root,r[key],r[key+"_sha256"])
    write_rows(root/"manifest.jsonl",manifest)
    write_rows(root/"annotations.jsonl",annotations)
    return summary

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="command",required=True)
    c=sub.add_parser("collect")
    c.add_argument("capture");c.add_argument("root")
    for key in ("pair-id","group","source","license","revision","expected-change"):
        c.add_argument("--"+key,required=True)
    q=sub.add_parser("prepare");q.add_argument("root")
    f=sub.add_parser("finalize");f.add_argument("root");f.add_argument("reviewer_a");f.add_argument("reviewer_b");f.add_argument("--adjudications")
    a=p.parse_args()
    if a.command=="collect":
        result=collect(a.capture,a.root,pair_id=a.pair_id,group=a.group,source=a.source,
                       license=a.license,revision=a.revision,expected_change=a.expected_change)
    elif a.command=="prepare":
        result={"pairs":prepare(a.root)}
    else:
        result=finalize(a.root,a.reviewer_a,a.reviewer_b,a.adjudications)
    print(json.dumps(result,indent=2))

if __name__=="__main__":
    main()
