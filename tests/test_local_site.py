import pytest
from pixelguard.local_site import validate_config,compare_files

CONFIG={"width":320,"height":200,"elements":[
    {"key":"a","selector":"#a","group":"buttons"},
    {"key":"b","selector":"#b","group":"buttons"}]}

def test_config():
    assert validate_config(CONFIG)[:2]==(320,200)
    with pytest.raises(ValueError):
        validate_config({**CONFIG,"width":9999})
    with pytest.raises(ValueError):
        validate_config({**CONFIG,"elements":[{**CONFIG["elements"][0],"allow_overlap":"false"}]})
    with pytest.raises(ValueError):
        validate_config({**CONFIG,"elements":[CONFIG["elements"][0]]*2})

@pytest.mark.browser
def test_compare(tmp_path):
    pytest.importorskip("playwright")
    a=tmp_path/"a.html";b=tmp_path/"b.html"
    html='<style>button{position:absolute;width:100px;height:30px;top:30px}#a{left:10px}#b{left:LEFTpx}</style><button id="a">A</button><button id="b">B</button>'
    a.write_text(html.replace("LEFT","160"))
    b.write_text(html.replace("LEFT","50"))
    r=compare_files(a,b,CONFIG,tmp_path/"report")
    assert r["status"]=="suspected_defect"
    assert (tmp_path/"report"/"report.html").exists()
    from hashlib import sha256
    import json
    folder=tmp_path/"report"
    for name,digest in r["capture_provenance"]["files"].items():
        assert sha256((folder/name).read_bytes()).hexdigest()==digest
    snapshot=json.loads((folder/"after-snapshot.json").read_text())
    assert snapshot["viewport"]==[320,200] and snapshot["dpr"]==1
    assert len(snapshot["elements"])==2
    b.write_text('<button id="a">A</button>')
    r=compare_files(a,b,CONFIG,tmp_path/"report")
    assert r["status"]=="review" and r["missing_after"]==["b"]
    assert not (folder/"after-snapshot.json").exists()
    assert "after-snapshot.json" not in r["capture_provenance"]["files"]

@pytest.mark.browser
def test_blocked_resources_require_review(tmp_path):
    pytest.importorskip("playwright")
    a=tmp_path/"a.html"
    b=tmp_path/"b.html"
    html='<button id="a">A</button><button id="b">B</button><img src="https://example.invalid/private?token=example">'
    a.write_text(html);b.write_text(html)
    r=compare_files(a,b,CONFIG,tmp_path/"blocked")
    assert r["status"]=="review"
    assert r["blocked_requests_before"]>=1 and r["blocked_requests_after"]>=1
    assert "example.invalid" not in (tmp_path/"blocked"/"report.json").read_text()
