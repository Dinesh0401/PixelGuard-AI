import functools
import http.server
import threading
from pathlib import Path
import pytest
from PIL import Image

@pytest.mark.browser
def test_static_site(tmp_path):
    pytest.importorskip("playwright")
    from playwright.sync_api import sync_playwright, expect
    handler=functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(Path(__file__).resolve().parents[1]/"site"))
    server=http.server.ThreadingHTTPServer(("127.0.0.1",0),handler)
    thread=threading.Thread(target=server.serve_forever,daemon=True)
    thread.start()
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch()
            try:
                page=browser.new_page()
                errors=[]
                page.on("pageerror",lambda e: errors.append(str(e)))
                page.goto(f"http://127.0.0.1:{server.server_port}/")
                for scenario,expected in (("overlap","suspected defect"),("clean","no detected regression"),("color","human review"),("offscreen","suspected defect")):
                    page.locator("#scenario").select_option(scenario)
                    page.locator("#run").click()
                    assert page.locator("#status").inner_text()==("review" if expected=="human review" else expected)
                page.locator("#view").select_option("heatmap")
                page.locator("#view").select_option("wipe")
                assert page.locator("#wipeControl").is_visible()
                page.locator("#wipe").press("ArrowRight")
                page.locator("#view").select_option("boxes")
                assert not page.locator("#wipeControl").is_visible()
                page.locator("#threshold").press("ArrowRight")
                expect(page.locator("#thresholdValue")).to_have_text("25")
                expect(page.locator("#status")).to_have_text("suspected defect")
                for name,color in (("a.png","white"),("b.png","black")):
                    Image.new("RGB",(32,32),color).save(tmp_path/name)
                page.locator("#fileA").set_input_files(str(tmp_path/"a.png"))
                page.locator("#fileB").set_input_files(str(tmp_path/"b.png"))
                page.locator("#compare").click()
                expect(page.locator("#status")).to_have_text("review")
                assert "Missing comparable geometry" in page.locator("#reason").inner_text()
                assert page.locator("#export").is_enabled()
                Image.new("RGB",(16,16),"white").save(tmp_path/"small.png")
                page.locator("#fileB").set_input_files(str(tmp_path/"small.png"))
                assert page.locator("#export").is_disabled()
                page.locator("#compare").click()
                expect(page.locator("#error")).to_contain_text("identical dimensions")
                assert page.locator("#export").is_disabled()
                assert page.locator("#status").inner_text()=="—"
                assert not errors
            finally:
                browser.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
