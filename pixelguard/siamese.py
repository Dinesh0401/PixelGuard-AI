"""Compact paired-image network; attention is not explicit image registration."""
import numpy as np
from PIL import Image,ImageOps
import torch
from torch import nn


def preprocess(image,size=128):
    """Preserve aspect ratio and explicitly encode padding validity."""
    image=image.convert("RGB")
    fitted=ImageOps.contain(image,(size,size),Image.Resampling.BILINEAR)
    canvas=Image.new("RGB",(size,size),(127,127,127))
    x,y=(size-fitted.width)//2,(size-fitted.height)//2
    canvas.paste(fitted,(x,y))
    rgb=np.asarray(canvas,dtype=np.float32)/255
    mask=np.zeros((size,size,1),np.float32)
    mask[y:y+fitted.height,x:x+fitted.width]=1
    return torch.from_numpy(np.concatenate((rgb,mask),axis=2).transpose(2,0,1).copy())


class Siamese(nn.Module):
    """Shared convolutional encoder and attention over paired spatial tokens."""
    def __init__(self):
        super().__init__()
        self.encoder=nn.Sequential(nn.Conv2d(4,16,5,stride=2,padding=2),nn.GELU(),
            nn.Conv2d(16,32,3,stride=2,padding=1),nn.GELU(),
            nn.Conv2d(32,48,3,stride=2,padding=1),nn.GELU(),
            nn.AdaptiveAvgPool2d((4,4)))
        self.project=nn.Linear(144,64)
        self.position=nn.Parameter(torch.zeros(1,16,64))
        layer=nn.TransformerEncoderLayer(64,4,128,dropout=.1,batch_first=True,norm_first=True)
        self.attention=nn.TransformerEncoder(layer,1,enable_nested_tensor=False)
        self.head=nn.Sequential(nn.LayerNorm(64),nn.Linear(64,1))

    def forward(self,a,b):
        x=self.encoder(a).flatten(2).transpose(1,2)
        y=self.encoder(b).flatten(2).transpose(1,2)
        z=self.project(torch.cat((x,y,(x-y).abs()),dim=-1))+self.position
        return self.head(self.attention(z).mean(1)).squeeze(-1)
