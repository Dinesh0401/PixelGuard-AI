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
    b.write_text('<button id="a">A</button>')
    r=compare_files(a,b,CONFIG,tmp_path/"missing")
    assert r["status"]=="review" and r["missing_after"]==["b"]
