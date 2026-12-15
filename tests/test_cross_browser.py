import pytest
from pixelguard.viewport_matrix import run

@pytest.mark.browser
def test_cross_browser(tmp_path):
    pytest.importorskip("playwright")
    a=tmp_path/"a.html";b=tmp_path/"b.html"
    html='<style>button{position:absolute;width:100px;height:30px;top:30px}#a{left:10px}#b{left:160px}EXTRA</style><button id="a">A</button><button id="b">B</button>'
    a.write_text(html.replace("EXTRA",""))
    b.write_text(html.replace("EXTRA","@media(max-width:400px){#b{left:50px}}"))
    config={"width":320,"height":200,"elements":[{"key":"a","selector":"#a","group":"buttons"},{"key":"b","selector":"#b","group":"buttons"}]}
    result=run(a,b,config,[{"width":320,"height":200},{"width":640,"height":360}],tmp_path/"matrix",engines=("chromium","firefox","webkit"))
    assert len(result["viewports"])==6
    assert result["status"]=="suspected_defect"
    for row in result["viewports"]:
        assert row["provenance"]["browser"]==row["engine"]
        assert row["status"]==("suspected_defect" if row["viewport"]["width"]==320 else "no_detected_regression")
