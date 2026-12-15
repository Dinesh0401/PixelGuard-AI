import pytest
torch=pytest.importorskip("torch")
from PIL import Image
from pixelguard.siamese import Siamese,preprocess


def test_preprocess_and_backward():
    x=preprocess(Image.new("RGB",(32,64),"white"))
    assert x.shape==(4,128,128)
    assert x[3].sum()==8192
    model=Siamese()
    logits=model(x.unsqueeze(0),x.unsqueeze(0))
    assert logits.shape==(1,)
    logits.sum().backward()
    assert torch.isfinite(model.head[1].weight.grad).all()
