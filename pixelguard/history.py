"""Local release history; recorded decisions are evidence, not ground truth."""
import argparse
import json
import sqlite3
from hashlib import sha256
from pathlib import Path
from datetime import datetime, timezone
from math import isfinite
from .viewport_matrix import aggregate

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)

def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def contained(root,name):
    path=(root/name).resolve()
    if not path.is_relative_to(root.resolve()) or not path.is_file():
        raise ValueError("missing or external evidence path")
    return path

def verify_matrix(path):
    path=Path(path)
    root=path.parent
    data=json.loads(path.read_text(encoding="utf-8"))
    rows=data["viewports"]
    if data["status"]!=aggregate(rows):
        raise ValueError("aggregate status mismatch")
    keys=set()
    normalized=[]
    for row in rows:
        v=row["viewport"]
        key=(row["engine"],v["width"],v["height"])
        if key in keys or key[0] not in ("chromium","firefox","webkit"):
            raise ValueError("duplicate or invalid engine/viewport")
        keys.add(key)
        report_path=contained(root,row["report"])
        report=json.loads(contained(report_path.parent,"report.json").read_text(encoding="utf-8"))
        p=report["capture_provenance"]
        if p!=row["provenance"] or p["browser"]!=key[0] or p["viewport"]!=list(key[1:]):
            raise ValueError("capture provenance mismatch")
        for field in ("status","changed_fraction","reason","capture_and_analysis_ms"):
            if report[field]!=row[field]:
                raise ValueError("matrix and report disagree")
        fraction=row["changed_fraction"]
        latency=row["capture_and_analysis_ms"]
        if not isfinite(fraction) or not 0<=fraction<=1 or not isfinite(latency) or latency<0:
            raise ValueError("invalid numeric evidence")
        for name in ("before.png","after.png"):
            if name not in p["files"]:
                raise ValueError("missing screenshot digest")
        for name,h in p["files"].items():
            if digest(contained(report_path.parent,name))!=h:
                raise ValueError("evidence hash mismatch")
        normalized.append({"engine":key[0],"width":key[1],"height":key[2],
                           "status":row["status"],"changed_fraction":fraction,
                           "config_sha256":p["config_sha256"],"browser_version":p["browser_version"],
                           "source_sha256":p["source_sha256"],"report_sha256":digest(report_path.parent/"report.json")})
    return {"status":data["status"],"matrix_sha256":digest(path),"rows":normalized}

def connect(path):
    db=sqlite3.connect(path)
    db.execute("PRAGMA foreign_keys=ON")
    db.executescript("""
    CREATE TABLE IF NOT EXISTS runs(
        id INTEGER PRIMARY KEY, release TEXT NOT NULL UNIQUE, recorded_at TEXT NOT NULL,
        matrix_sha256 TEXT NOT NULL, status TEXT NOT NULL, evidence TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS approvals(
        id INTEGER PRIMARY KEY, run_id INTEGER NOT NULL REFERENCES runs(id),
        actor TEXT NOT NULL, reason TEXT NOT NULL, recorded_at TEXT NOT NULL);
    """)
    return db

def record(db,release,matrix):
    if not isinstance(release,str) or not release.strip():
        raise ValueError("release identifier required")
    evidence=verify_matrix(matrix)
    with db:
        cursor=db.execute("INSERT INTO runs(release,recorded_at,matrix_sha256,status,evidence) VALUES(?,?,?,?,?)",
                          (release,datetime.now(timezone.utc).isoformat(),evidence["matrix_sha256"],
                           evidence["status"],canonical(evidence)))
    return cursor.lastrowid

def get(db,run_id):
    row=db.execute("SELECT id,release,status,evidence FROM runs WHERE id=?",(run_id,)).fetchone()
    if row is None:
        raise ValueError("unknown run")
    return {"id":row[0],"release":row[1],"status":row[2],**json.loads(row[3])}

def approve(db,run_id,actor,reason):
    """Explicit local acknowledgement; does not modify source files or CI status."""
    if not actor.strip() or not reason.strip():
        raise ValueError("actor and reason required")
    run=get(db,run_id)
    if run["status"]=="suspected_defect":
        raise ValueError("suspected defects cannot become approved baselines")
    with db:
        cursor=db.execute("INSERT INTO approvals(run_id,actor,reason,recorded_at) VALUES(?,?,?,?)",
                           (run_id,actor,reason,datetime.now(timezone.utc).isoformat()))
    return cursor.lastrowid

def compare(db,old_id,new_id):
    a,b=get(db,old_id),get(db,new_id)
    def keyed(run):
        return {(r["engine"],r["width"],r["height"]):r for r in run["rows"]}
    old,new=keyed(a),keyed(b)
    rows=[]
    for key in sorted(old.keys()|new.keys()):
        x,y=old.get(key),new.get(key)
        comparable=bool(x and y and x["config_sha256"]==y["config_sha256"] and
                        x["browser_version"]==y["browser_version"] and
                        x["source_sha256"][0]==y["source_sha256"][0])
        rows.append({"engine":key[0],"width":key[1],"height":key[2],
                     "previous":x["status"] if x else None,"current":y["status"] if y else None,
                     "comparable":comparable,
                     "changed_fraction_delta":y["changed_fraction"]-x["changed_fraction"] if comparable else None})
    return {"previous":a["release"],"current":b["release"],"rows":rows}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db",default="pixelguard-history.sqlite3")
    sub=p.add_subparsers(dest="command",required=True)
    r=sub.add_parser("record");r.add_argument("release");r.add_argument("matrix")
    a=sub.add_parser("approve");a.add_argument("run_id",type=int);a.add_argument("--actor",required=True);a.add_argument("--reason",required=True)
    c=sub.add_parser("compare");c.add_argument("old_id",type=int);c.add_argument("new_id",type=int)
    sub.add_parser("list")
    args=p.parse_args()
    db=connect(args.db)
    try:
        if args.command=="record":
            out={"run_id":record(db,args.release,args.matrix)}
        elif args.command=="approve":
            out={"approval_id":approve(db,args.run_id,args.actor,args.reason)}
        elif args.command=="compare":
            out=compare(db,args.old_id,args.new_id)
        else:
            out=[{"id":r[0],"release":r[1],"status":r[2],"recorded_at":r[3]} for r in db.execute("SELECT id,release,status,recorded_at FROM runs ORDER BY id")]
        print(json.dumps(out,indent=2))
    finally:
        db.close()

if __name__=="__main__":
    main()
