import json
from hashlib import sha256
import sqlite3
import pytest
from pixelguard.history import connect,record,approve,compare

def fixture(root,status="review",fraction=.1,reference="a",rendered_reference="before.png"):
    root.mkdir()
    folder=root/"320x200";folder.mkdir()
    for name in ("before.png","after.png"):
        (folder/name).write_bytes((rendered_reference if name=="before.png" else name).encode())
    p={"browser":"chromium","browser_version":"1","viewport":[320,200],
       "config_sha256":"cfg","source_sha256":[reference,"b"],
       "files":{name:sha256((folder/name).read_bytes()).hexdigest() for name in ("before.png","after.png")}}
    report={"status":status,"changed_fraction":fraction,"reason":"test","capture_and_analysis_ms":1,
            "capture_provenance":p}
    (folder/"report.json").write_text(json.dumps(report))
    (folder/"report.html").write_text("fixture")
    row={k:report[k] for k in ("status","changed_fraction","reason","capture_and_analysis_ms")}
    row.update(engine="chromium",viewport={"width":320,"height":200},report="320x200/report.html",provenance=p)
    path=root/"matrix.json"
    path.write_text(json.dumps({"status":status,"viewports":[row]}))
    return path

def test_history(tmp_path):
    db=connect(":memory:")
    a=record(db,"v1",fixture(tmp_path/"one"))
    b=record(db,"v2",fixture(tmp_path/"two","suspected_defect",.3))
    assert compare(db,a,b)["rows"][0]["changed_fraction_delta"]==pytest.approx(.2)
    assert approve(db,a,"reviewer","intentional change")==1
    with pytest.raises(ValueError,match="suspected"):
        approve(db,b,"reviewer","reason")
    c=record(db,"v3",fixture(tmp_path/"three",reference="different"))
    assert compare(db,a,c)["rows"][0]["changed_fraction_delta"] is None
    d=record(db,"v4",fixture(tmp_path/"four",rendered_reference="changed render"))
    assert compare(db,a,d)["rows"][0]["changed_fraction_delta"] is None
    with pytest.raises(sqlite3.IntegrityError):
        record(db,"v1",tmp_path/"one"/"matrix.json")
    db.close()

def test_tamper(tmp_path):
    path=fixture(tmp_path/"run")
    (path.parent/"320x200"/"after.png").write_bytes(b"tampered")
    db=connect(":memory:")
    with pytest.raises(ValueError,match="hash mismatch"):
        record(db,"v1",path)
    assert db.execute("SELECT count(*) FROM runs").fetchone()[0]==0
    db.close()

def test_html_report(tmp_path):
    from pixelguard.history import render_history
    db=connect(":memory:")
    run_id=record(db,"<script>alert(1)</script>",fixture(tmp_path/"run"))
    approve(db,run_id,"reviewer","<b>intentional</b>")
    out=tmp_path/"history.html"
    render_history(db,out)
    html=out.read_text()
    assert "<script>alert" not in html
    assert "&lt;script&gt;" in html
    assert "&lt;b&gt;intentional" in html
    db.close()
