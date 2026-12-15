import pytest
from pixelguard.temporal import Persistence


def test_warmup_and_persistence():
    p=Persistence(3,2)
    assert p.update("suspected_defect")=="warming_up"
    assert p.update("no_detected_regression")=="warming_up"
    assert p.update("suspected_defect")=="persistent_defect"
    assert p.update("no_detected_regression")=="no_persistent_defect"


def test_review_not_negative():
    p=Persistence(2,2)
    p.update("suspected_defect")
    assert p.update("review")=="review"


def test_invalid_config():
    with pytest.raises(ValueError):
        Persistence(2,3)
