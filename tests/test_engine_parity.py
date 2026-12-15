import json
import random
import shutil
import subprocess
from dataclasses import asdict
from pathlib import Path

import pytest
from PIL import Image
from pixelguard.decision import analyze
from pixelguard.geometry import Box,Element


@pytest.mark.skipif(shutil.which("node") is None,reason="Node.js optional")
def test_cross_language_parity():
    rng=random.Random(42)
    cases=[]
    expected=[]
    w,h=24,24
    prior=[Element("a",Box(1,1,7,7),"g"),Element("b",Box(13,1,7,7),"g")]
    for i in range(24):
        a=Image.new("RGB",(w,h),(255,255,255))
        b=a.copy()
        for y in range(2,2+i%8):
            for x in range(3,3+i%7):
                b.putpixel((x,y),(rng.randrange(256),0,0))
        current=[prior[0],Element("b",Box(5 if i%3==0 else 13,1,7,7),"g")]
        p=prior if i%5 else []
        c=current if i%5 else []
        cases.append({"a":list(a.convert("RGBA").tobytes()),"b":list(b.convert("RGBA").tobytes()),
                      "w":w,"h":h,"p":[asdict(e) for e in p],"c":[asdict(e) for e in c]})
        expected.append(asdict(analyze(a,b,p,c)))
    engine=Path(__file__).resolve().parents[1]/"site"/"engine.js"
    script="""const fs=require('node:fs');const e=require(process.argv[1]);const rows=JSON.parse(fs.readFileSync(0,'utf8'));console.log(JSON.stringify(rows.map(r=>e.triage(r.a,r.b,r.w,r.h,r.p,r.c))));"""
    actual=json.loads(subprocess.run(["node","-e",script,str(engine)],input=json.dumps(cases),text=True,capture_output=True,check=True,timeout=30).stdout)
    for py,js in zip(expected,actual):
        assert py["status"]==js["status"]
        assert py["changed_fraction"]==pytest.approx(js["changed_fraction"])
        assert py["regions"]==js["regions"]
        assert len(py["findings"])==len(js["findings"])
        for a,b in zip(py["findings"],js["findings"]):
            assert a["kind"]==b["kind"]
            assert list(a["keys"])==b["keys"]
            assert a["score"]==pytest.approx(b["score"])
