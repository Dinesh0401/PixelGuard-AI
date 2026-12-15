import json
import pytest
from PIL import Image
from pixelguard.reviewer import load_packet,export_labels

def packet(tmp_path):
    for name in ("a.png","b.png"):
        Image.new("RGB",(16,16)).save(tmp_path/name)
    row={"id":"pair","before":"a.png","after":"b.png","expected_change":"Text remains visible","defect":None}
    (tmp_path/"labels.jsonl").write_text(json.dumps(row))
    return row

def test_export(tmp_path):
    packet(tmp_path)
    _,rows=load_packet(tmp_path)
    with pytest.raises(ValueError):
        export_labels(rows,{})
    assert json.loads(export_labels(rows,{"pair":True}))=={"id":"pair","defect":True}

def test_reject_external_path_and_prelabel(tmp_path):
    row=packet(tmp_path)
    for altered in ({**row,"before":"../outside.png"},{**row,"defect":True}):
        (tmp_path/"labels.jsonl").write_text(json.dumps(altered))
        with pytest.raises(ValueError):
            load_packet(tmp_path)
