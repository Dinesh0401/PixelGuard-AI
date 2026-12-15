from hashlib import sha256
import json
import pytest
from PIL import Image
from pixelguard.external import validate,run


def record(tmp_path):
    a=tmp_path/"a.png"
    b=tmp_path/"b.png"
    Image.new("RGB",(20,20),"white").save(a)
    Image.new("RGB",(20,20),"black").save(b)
    return {"id":"a","group":"app1","split":"test","defect":True,
            "before":"a.png","after":"b.png","source":"test fixture","license":"test fixture",
            "before_sha256":sha256(a.read_bytes()).hexdigest(),
            "after_sha256":sha256(b.read_bytes()).hexdigest()}


def test_group_leakage(tmp_path):
    a=record(tmp_path)
    with pytest.raises(ValueError,match="group leakage"):
        validate([a,{**a,"id":"b","split":"train"}])


def test_hash_leakage(tmp_path):
    a=record(tmp_path)
    with pytest.raises(ValueError,match="image leakage"):
        validate([a,{**a,"id":"b","group":"app2","split":"train"}])


def test_run_and_tamper(tmp_path):
    a=record(tmp_path)
    manifest=tmp_path/"pairs.jsonl"
    manifest.write_text(json.dumps(a))
    assert run(manifest,tmp_path/"out.json")["metrics"]["tp"]==1
    (tmp_path/"a.png").write_bytes(b"tampered")
    with pytest.raises(ValueError,match="hash mismatch"):
        run(manifest,tmp_path/"out.json")
