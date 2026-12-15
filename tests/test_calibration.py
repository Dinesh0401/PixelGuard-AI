import pytest
from pixelguard.calibration import calibrate,predict_set,decide


def test_rank_and_small_sample():
    rows=[(0.1,False),(0.8,True),(0.4,False)]
    assert calibrate(rows,0.5)==pytest.approx(0.2)
    assert calibrate(rows,0.1)==1


def test_prediction_sets():
    assert decide(0.9,0.3) is True
    assert decide(0.1,0.3) is False
    assert predict_set(0.5,0.3)==frozenset()
    assert predict_set(0.5,0.6)==frozenset((True,False))
    assert decide(0.5,0.6) is None


def test_validation():
    with pytest.raises(ValueError):
        calibrate([])
    with pytest.raises(ValueError):
        predict_set(float("nan"),0.5)
