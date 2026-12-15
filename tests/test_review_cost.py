import pytest
from pixelguard.review_cost import expected_cost

def test_cost():
    metrics={"tp":24,"fp":0,"tn":6,"fn":0,"review_positive":6,"review_negative":12}
    perfect=expected_cost(metrics)
    assert perfect["expected_total_cost"]==9
    imperfect=expected_cost(metrics,reviewer_sensitivity=.5,reviewer_specificity=.75)
    assert imperfect["expected_missed_defects_after_review"]==3
    assert imperfect["expected_false_alerts_after_review"]==3
    assert imperfect["expected_total_cost"]==42

def test_invalid():
    metrics={k:0 for k in ("tp","fp","tn","fn","review_positive","review_negative")}
    with pytest.raises(ValueError):
        expected_cost(metrics)
    with pytest.raises(ValueError):
        expected_cost({**metrics,"tp":1},reviewer_sensitivity=1.5)
    with pytest.raises(ValueError):
        expected_cost({**metrics,"tp":1},review_cost=-1)
