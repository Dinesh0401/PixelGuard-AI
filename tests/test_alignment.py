import numpy as np
import pytest
from PIL import Image
from pixelguard.alignment import align,features

def test_identity():
    im=Image.new("RGB",(32,64),"white")
    f=features(im,im)
    assert f.shape==(15,)
    assert np.allclose(f[:12],0)
    assert f[12]==1

def test_shift():
    a=np.zeros((24,24),dtype=np.float32)
    a[6:12,6:12]=1
    b=np.zeros_like(a)
    b[6:12,8:14]=1
    m=np.ones_like(a,dtype=bool)
    result=align(a,m,b,m)
    assert result[1:3]==(-2,0)
    assert result[-1].mean()==0

def test_invalid_radius():
    a=np.ones((2,2))
    with pytest.raises(ValueError):
        align(a,a.astype(bool),a,a.astype(bool),radius=2)
