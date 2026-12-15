from PIL import Image
from pixelguard.scry import predict,bootstrap


def test_normalization():
    a=Image.new("RGB",(16,32),"white")
    b=Image.new("RGB",(32,64),"black")
    assert predict(a,b)=={"native_pixel":None,"normalized_pixel":True}
    assert predict(a,a)=={"native_pixel":False,"normalized_pixel":False}


def test_group_bootstrap():
    rows=[{"group":"a","truth":True,"native_pixel":True},
          {"group":"b","truth":False,"native_pixel":False}]
    result=bootstrap(rows,"native_pixel",repeats=30)
    assert result["coverage"]["95_percentile_interval"]==[1,1]
    assert bootstrap(rows[:1],"native_pixel") is None
