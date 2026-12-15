import pytest
from pixelguard.viewport_matrix import validate_viewports,aggregate,run

CONFIG={"width":320,"height":200,"elements":[{"key":"a","selector":"#a","group":"buttons"},{"key":"b","selector":"#b","group":"buttons"}]}

def test_aggregate_and_config():
    assert aggregate([{"status":"review"},{"status":"suspected_defect"}])=="suspected_defect"
    assert aggregate([{"status":"no_detected_regression"},{"status":"review"}])=="review"
    assert aggregate([{"status":"no_detected_regression"}])=="no_detected_regression"
    v={"width":320,"height":200}
    with pytest.raises(ValueError):
        validate_viewports([v,v],CONFIG)
    with pytest.raises(ValueError):
        validate_viewports([{**v,"elements":CONFIG["elements"]}],CONFIG)

@pytest.mark.browser
def test_responsive_only_fault(tmp_path):
    pytest.importorskip("playwright")
    a=tmp_path/"a.html";b=tmp_path/"b.html"
    html='<style>button{position:absolute;width:100px;height:30px;top:30px}#a{left:10px}#b{left:160px}EXTRA</style><button id="a">A</button><button id="b">B</button>'
    a.write_text(html.replace("EXTRA",""))
    b.write_text(html.replace("EXTRA","@media(max-width:400px){#b{left:50px}}"))
    output=tmp_path/"matrix"
    result=run(a,b,CONFIG,[{"width":320,"height":200},{"width":640,"height":360}],output)
    assert [r["status"] for r in result["viewports"]]==["suspected_defect","no_detected_regression"]
    assert result["status"]=="suspected_defect"
    assert (output/"index.html").is_file()
    assert (output/"320x200"/"report.html").is_file()
    with pytest.raises(FileExistsError):
        run(a,b,CONFIG,[{"width":320,"height":200}],output)

    from pixelguard.history import connect,record,get,approve
    db=connect(":memory:")
    run_id=record(db,"responsive-fixture",output/"matrix.json")
    assert get(db,run_id)["status"]=="suspected_defect"
    assert len(get(db,run_id)["rows"])==2
    with pytest.raises(ValueError,match="suspected"):
        approve(db,run_id,"test reviewer","test only")
    db.close()
