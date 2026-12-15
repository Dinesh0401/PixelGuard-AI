import numpy as np
import pytest
from PIL import Image
from pixelguard.geometry import Box, Element, inspect, regressions
from pixelguard.vision import change_mask, regions
from pixelguard.decision import analyze
from pixelguard.fixtures import scene
from pixelguard.benchmark import evaluate


def test_iou_and_disjoint():
    a,b=Box(0,0,10,10),Box(5,0,10,10)
    assert a.intersection(b)==50
    assert a.iou(b)==pytest.approx(1/3)
    assert a.iou(Box(10,0,1,1))==0


def test_invalid_box():
    with pytest.raises(ValueError):
        Box(0,0,0,2)


def test_signed_rgb_difference_and_threshold():
    a=Image.new("RGB",(2,2),(255,0,0))
    b=Image.new("RGB",(2,2),(0,0,0))
    assert change_mask(a,b,24).all()
    assert not change_mask(a,b,255).any()
    with pytest.raises(ValueError):
        change_mask(a,Image.new("RGB",(3,2)))


def test_regions_four_connected():
    mask=np.array([[1,0],[0,1]],dtype=bool)
    assert len(regions(mask,1))==2
    assert regions(mask,2)==[]


def test_intentional_overlap_and_existing_violation():
    vp=Box(0,0,100,100)
    a=Element("a",Box(0,0,20,20))
    b=Element("b",Box(5,5,20,20),allow_overlap=True)
    assert inspect([a,b],vp)==[]
    findings=inspect([a,Element("b",b.box)],vp)
    assert len(findings)==1
    assert regressions(findings,findings)==[]


@pytest.mark.parametrize("case,status",[("unchanged","no_detected_regression"),
    ("color_change","review"),("overlap","suspected_defect"),("offscreen","suspected_defect")])
def test_fixture_cases(case,status):
    a,prior=scene(3,"unchanged")
    b,current=scene(3,case)
    assert analyze(a,b,prior,current).status==status


def test_missing_metadata_abstains():
    a,_=scene(0,"unchanged")
    assert analyze(a,a).status=="review"


def test_identity_change_abstains():
    a,prior=scene(0,"unchanged")
    assert analyze(a,a,prior,prior[:1]).status=="review"


def test_benchmark_accounting():
    result=evaluate(count=2)
    assert result["samples"]==8
    assert result["results"]["pixel"]["fp"]==2
    assert result["results"]["fusion"]["review_negative"]==2
    assert result["results"]["fusion"]["tp"]==4


def test_scope_and_small_change_review():
    image,prior=scene(0,"unchanged")
    assert analyze(image,image,[],[]).status=="review"
    modified=[Element(e.key,e.box,"changed",e.allow_overlap) for e in prior]
    assert analyze(image,image,prior,modified).status=="review"
    modified=[Element(e.key,e.box,e.group,not e.allow_overlap) for e in prior]
    assert analyze(image,image,prior,modified).status=="review"
    b=image.copy()
    b.putpixel((0,0),(255,255,255))
    r=analyze(image,b,prior,prior)
    assert r.changed_fraction>0 and not r.regions and r.status=="review"
