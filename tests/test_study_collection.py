import json
from hashlib import sha256
from pathlib import Path
import pytest
from PIL import Image
from pixelguard.study_collection import collect,prepare,finalize,read_rows,write_rows
from pixelguard.web_study import run

def capture(tmp_path):
    folder=tmp_path/"capture"
    folder.mkdir()
    for n,c in (("before.png","white"),("after.png","black")):
        Image.new("RGB",(32,32),c).save(folder/n)
    files={p.name:sha256(p.read_bytes()).hexdigest() for p in folder.iterdir()}
    (folder/"report.json").write_text(json.dumps({"status":"suspected_defect","capture_provenance":{"files":files}}))
    return folder

def add(folder,root):
    return collect(folder,root,pair_id="pair-1",group="app-1",source="synthetic test",
                   license="test only",revision="fixture-1",expected_change="Text should remain visible")

def test_handoff(tmp_path):
    folder=capture(tmp_path)
    root=tmp_path/"study"
    add(folder,root)
    assert prepare(root)==1
    assert not list(root.rglob("report.json"))
    from zipfile import ZipFile
    with ZipFile(root/"review_packets"/"reviewer_a.zip") as packet:
        assert set(packet.namelist())=={"labels.jsonl","pairs/pair-1/before.png","pairs/pair-1/after.png"}
    a=root/"review_packets"/"reviewer_a.jsonl"
    b=root/"review_packets"/"reviewer_b.jsonl"
    assert read_rows(a)[0]["defect"] is None
    assert "status" not in read_rows(a)[0]
    with pytest.raises(ValueError,match="completed"):
        finalize(root,a,b)
    write_rows(a,[{"id":"pair-1","defect":True}])
    write_rows(b,[{"id":"pair-1","defect":False}])
    with pytest.raises(ValueError,match="unresolved"):
        finalize(root,a,b)
    assert not (root/"manifest.jsonl").exists()
    adj=root/"adj.jsonl"
    write_rows(adj,[{"id":"pair-1","defect":True,"reason":"Synthetic test adjudication"}])
    assert finalize(root,a,b,adj)["ready"]
    r=run(root/"manifest.jsonl",root/"annotations.jsonl",root/"result.json")
    assert r["metrics"]["pixel"]["tp"]==1
    assert r["metrics"]["fusion"]["review_positive"]==1
    with pytest.raises(ValueError,match="already exists"):
        finalize(root,a,b,adj)

def test_tampering_and_duplicate(tmp_path):
    folder=capture(tmp_path);root=tmp_path/"study"
    row=add(folder,root)
    with pytest.raises(FileExistsError):
        add(folder,root)
    (root/row["before"]).write_bytes(b"tampered")
    with pytest.raises(ValueError,match="hash mismatch"):
        prepare(root)
