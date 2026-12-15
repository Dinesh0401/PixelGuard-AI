from pixelguard.promotion import assess


def test_pass_is_not_production_approval():
    r=assess({"coverage":.9,"recall":.85,"false_alert_rate":.01,"selective_risk":.02})
    assert r["eligible_for_further_validation"]
    assert not r["production_approved"]


def test_fail_closed():
    assert not assess({})["eligible_for_further_validation"]
    assert not assess({"coverage":.01,"recall":0,"false_alert_rate":.03,"selective_risk":1})["eligible_for_further_validation"]
