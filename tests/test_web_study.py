from PIL import Image
from pixelguard.geometry import Box,Element
from pixelguard.web_study import compare


def test_missing_geometry():
    a=Image.new("RGB",(100,100),"white")
    assert compare(a,a,None,None)=={"pixel":False,"geometry":None,"fusion":None}
    assert compare(a,Image.new("RGB",(99,100)),None,None)=={"pixel":None,"geometry":None,"fusion":None}


def test_geometry_corroboration():
    a=Image.new("RGB",(100,100),"white")
    b=Image.new("RGB",(100,100),"black")
    prior=[Element("a",Box(0,0,20,20)),Element("b",Box(40,0,20,20))]
    current=[prior[0],Element("b",Box(5,0,20,20))]
    assert compare(a,b,prior,current)=={"pixel":True,"geometry":True,"fusion":True}
    assert compare(a,a,prior,current)["fusion"] is None
    assert compare(a,b,prior,prior)["fusion"] is None

def test_manifest_and_review(tmp_path):
    import json
    from hashlib import sha256
    import pytest
    from pixelguard.web_study import run

    def put(name,content):
        path=tmp_path/name
        path.write_bytes(content)
        return sha256(content).hexdigest()
    for name,color in (("a.png","white"),("b.png","black")):
        Image.new("RGB",(100,100),color).save(tmp_path/name)
    def snapshot(x):
        return json.dumps({"viewport":[100,100],"dpr":1,"elements":[
            {"key":"a","group":"g","box":{"x":0,"y":0,"width":20,"height":20}},
            {"key":"b","group":"g","box":{"x":x,"y":0,"width":20,"height":20}}]}).encode()
    sa=put("a.json",snapshot(40))
    sb=put("b.json",snapshot(5))
    row={"id":"case","group":"synthetic-test-only","split":"test","defect":True,
         "source":"unit test","license":"unit test","before":"a.png","after":"b.png",
         "before_sha256":sha256((tmp_path/"a.png").read_bytes()).hexdigest(),
         "after_sha256":sha256((tmp_path/"b.png").read_bytes()).hexdigest(),
         "before_snapshot":"a.json","after_snapshot":"b.json",
         "before_snapshot_sha256":sa,"after_snapshot_sha256":sb}
    manifest=tmp_path/"manifest.jsonl"
    manifest.write_text(json.dumps(row))
    annotations=tmp_path/"annotations.jsonl"
    annotations.write_text(json.dumps({"id":"case","reviewer_a":True,"reviewer_b":True}))
    assert run(manifest,annotations,tmp_path/"out.json")["metrics"]["fusion"]["tp"]==1
    annotations.write_text(json.dumps({"id":"case","reviewer_a":True,"reviewer_b":False}))
    with pytest.raises(ValueError,match="unresolved"):
        run(manifest,annotations,tmp_path/"out.json")
    annotations.write_text(json.dumps({"id":"case","reviewer_a":True,"reviewer_b":True}))
    (tmp_path/"a.json").write_text("tampered")
    with pytest.raises(ValueError,match="hash mismatch"):
        run(manifest,annotations,tmp_path/"out.json")

def test_spatial_and_scope_consistency():
    a=Image.new("RGB",(100,100),"white")
    b=a.copy()
    b.paste("black",(80,80,100,100))
    prior=[Element("a",Box(0,0,20,20)),Element("b",Box(40,0,20,20))]
    current=[prior[0],Element("b",Box(5,0,20,20))]
    assert compare(a,b,prior,current)=={"pixel":True,"geometry":True,"fusion":None}
    drift=[Element(e.key,e.box,"different") for e in prior]
    assert compare(a,a,prior,drift)=={"pixel":False,"geometry":None,"fusion":None}
    b=a.copy()
    b.putpixel((0,0),(0,0,0))
    assert compare(a,b,prior,prior)["fusion"] is None
