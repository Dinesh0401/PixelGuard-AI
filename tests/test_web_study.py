from PIL import Image
from pixelguard.geometry import Box,Element
from pixelguard.web_study import compare


def test_missing_geometry():
    a=Image.new("RGB",(100,100),"white")
    assert compare(a,a,None,None)=={"pixel":False,"geometry":None,"fusion":None}
    assert compare(a,Image.new("RGB",(99,100)),None,None)=={"pixel":None,"geometry":None,"fusion":None}


def test_geometry_corroboration():
    a=Image.new("RGB",(100,100),"white")
    b=Image.new("RGB",(100,100),"black")
    prior=[Element("a",Box(0,0,20,20)),Element("b",Box(40,0,20,20))]
    current=[prior[0],Element("b",Box(5,0,20,20))]
    assert compare(a,b,prior,current)=={"pixel":True,"geometry":True,"fusion":True}
    assert compare(a,a,prior,current)["fusion"] is None
    assert compare(a,b,prior,prior)["fusion"] is None
