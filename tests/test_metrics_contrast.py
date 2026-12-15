import pytest
from pixelguard.metrics import Observation,summarize
from pixelguard.contrast import contrast_ratio,luminance,parse_rgb
from pixelguard.browser_evidence import Evidence,new_evidence


def test_selective_metrics():
    m=summarize([Observation(True,True,1),Observation(True,None,2),
                 Observation(False,False,3),Observation(False,None,4)])
    assert m["coverage"]==0.5
    assert m["recall"]==0.5
    assert m["precision"]==1
    assert m["selective_risk"]==0
    assert m["review_rate"]==0.5
    assert m["p95_ms"]==4


def test_empty_and_invalid():
    with pytest.raises(ValueError):
        summarize([])
    with pytest.raises(ValueError):
        Observation(True,False,-1)


def test_luminance():
    assert luminance((255,255,255))==pytest.approx(1)
    assert luminance((0,0,0))==0
    assert contrast_ratio((255,255,255),(0,0,0))==pytest.approx(21)
    assert contrast_ratio((100,100,100),(100,100,100))==1
    assert parse_rgb("rgba(0, 0, 0, 0.5)") is None
    assert parse_rgb("rgb(255, 0, 1)")== (255,0,1)


def test_regression_only():
    a=Evidence("x","clipping",1)
    b=Evidence("y","low_contrast",0.2)
    assert new_evidence([a],[a,b])==[b]
