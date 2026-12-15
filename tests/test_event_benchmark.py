from pixelguard.event_benchmark import evaluate


def test_events():
    r=evaluate()
    assert r["metrics"]["raw"]["false_alert_frames"]==2
    assert r["metrics"]["filtered"]["false_alert_frames"]==0
    assert r["metrics"]["filtered"]["detected_events"]==2
    assert r["metrics"]["filtered"]["delay_frames"]==[2,3]
