import pytest
from pathlib import Path
pytest.importorskip("streamlit")
pytest.importorskip("playwright")
from streamlit.testing.v1 import AppTest


def test_demo_interaction():
    app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/"pixelguard"/"demo.py"),default_timeout=60).run()
    assert not app.exception
    app.sidebar.selectbox[1].set_value("paint_failure")
    app.sidebar.button[0].click().run(timeout=60)
    assert not app.exception
    assert app.metric[0].value=="Human review"
