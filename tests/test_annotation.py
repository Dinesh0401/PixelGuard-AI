import pytest
from pixelguard.annotation import audit


def test_kappa_and_unresolved():
    rows=[{"id":"1","reviewer_a":True,"reviewer_b":True},
          {"id":"2","reviewer_a":False,"reviewer_b":False},
          {"id":"3","reviewer_a":True,"reviewer_b":False},
          {"id":"4","reviewer_a":False,"reviewer_b":True}]
    r=audit(rows)
    assert r["observed_agreement"]==.5
    assert r["cohen_kappa"]==0
    assert r["unresolved"]==["3","4"]
    assert not r["ready"]
    for row in rows[2:]:
        row.update(adjudicated=True,adjudication_reason="reviewed expected state")
    assert audit(rows)["ready"]


def test_constant_and_missing_reason():
    assert audit([{"id":"1","reviewer_a":True,"reviewer_b":True}])["cohen_kappa"] is None
    with pytest.raises(ValueError):
        audit([{"id":"1","reviewer_a":True,"reviewer_b":False,"adjudicated":True}])
