import json
import sys
from pathlib import Path
import pytest
from PIL import Image

def test_reviewer_ui(tmp_path, monkeypatch):
    pytest.importorskip("streamlit")
    from streamlit.testing.v1 import AppTest
    for name in ("before.png","after.png"):
        Image.new("RGB",(32,32),"white").save(tmp_path/name)
    rows=[{"id":"one","before":"before.png","after":"after.png","expected_change":"Text remains visible","defect":None},
          {"id":"two","before":"before.png","after":"after.png","expected_change":"Button remains usable","defect":None}]
    (tmp_path/"labels.jsonl").write_text("".join(json.dumps(r)+"\n" for r in rows))
    script=Path(__file__).resolve().parents[1]/"pixelguard"/"reviewer.py"
    monkeypatch.setattr(sys,"argv",[str(script),str(tmp_path)])
    app=AppTest.from_file(str(script)).run()
    assert not app.exception
    app.radio[0].set_value("Defect").run()
    assert not app.exception
    assert app.session_state["answers"]=={"one":True}
    app.number_input[0].set_value(2).run()
    app.radio[0].set_value("No defect").run()
    assert not app.exception
    assert app.session_state["answers"]=={"one":True,"two":False}
    app.number_input[0].set_value(1).run()
    assert app.radio[0].value=="Defect"
