"""Optional CNN research baseline. Synthetic data is not deployment evidence."""
import argparse
import json
import random
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.utils.data import Dataset, DataLoader
from .fixtures import CASES, scene


class Pairs(Dataset):
    def __init__(self, templates):
        self.samples=[(t,c) for t in templates for c in CASES]

    def __len__(self):
        return len(self.samples)

    def __getitem__(self,index):
        template,case=self.samples[index]
        a,_=scene(template,"unchanged")
        b,_=scene(template,case)
        a=np.asarray(a.resize((160,100)),dtype=np.float32)/255
        b=np.asarray(b.resize((160,100)),dtype=np.float32)/255
        pair=np.concatenate([a,b,np.abs(a-b)],axis=2).transpose(2,0,1).copy()
        return torch.from_numpy(pair),torch.tensor(float(case in ("overlap","offscreen")))


def model():
    return nn.Sequential(
        nn.Conv2d(9,16,3,padding=1),nn.ReLU(),nn.MaxPool2d(2),
        nn.Conv2d(16,32,3,padding=1),nn.ReLU(),nn.MaxPool2d(2),
        nn.Conv2d(32,32,3,padding=1),nn.ReLU(),
        nn.AdaptiveAvgPool2d((4,4)),nn.Flatten(),nn.Linear(512,1))


def score(net,loader,device):
    net.eval()
    n=0
    loss=0.0
    counts={"tp":0,"fp":0,"tn":0,"fn":0}
    with torch.no_grad():
        for x,y in loader:
            x,y=x.to(device),y.to(device)
            logits=net(x).squeeze(1)
            loss+=nn.functional.binary_cross_entropy_with_logits(logits,y,reduction="sum").item()
            n+=len(y)
            pred=logits>=0
            truth=y.bool()
            for k,mask in (("tp",pred&truth),("fp",pred&~truth),("tn",~pred&~truth),("fn",~pred&truth)):
                counts[k]+=int(mask.sum().item())
    tp,fp,tn,fn=(counts[k] for k in ("tp","fp","tn","fn"))
    return {"loss":loss/n,"samples":n,**counts,"accuracy":(tp+tn)/n,
            "precision":tp/(tp+fp) if tp+fp else None,
            "recall":tp/(tp+fn) if tp+fn else None}


def train(epochs=5,seed=42,device="auto",output="artifacts/cnn"):
    if epochs<1:
        raise ValueError("epochs must be positive")
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    device=torch.device(("cuda" if torch.cuda.is_available() else "cpu") if device=="auto" else device)
    train_ids=list(range(64))
    val_ids=list(range(100,116))
    test_ids=list(range(200,216))
    # The fixture uses two modulo offsets; prohibit exact geometry template reuse.
    signatures=lambda ids:{(i%31,i%19) for i in ids}
    assert not (signatures(train_ids)&signatures(val_ids) or
                signatures(train_ids)&signatures(test_ids) or
                signatures(val_ids)&signatures(test_ids))
    loaders=[DataLoader(Pairs(ids),batch_size=16,shuffle=(j==0),
                        generator=torch.Generator().manual_seed(seed))
             for j,ids in enumerate((train_ids,val_ids,test_ids))]
    net=model().to(device)
    optimizer=torch.optim.AdamW(net.parameters(),lr=0.001)
    best_loss=float("inf")
    best=None
    history=[]
    for epoch in range(epochs):
        net.train()
        for x,y in loaders[0]:
            x,y=x.to(device),y.to(device)
            optimizer.zero_grad()
            loss=nn.functional.binary_cross_entropy_with_logits(net(x).squeeze(1),y)
            loss.backward()
            optimizer.step()
        val=score(net,loaders[1],device)
        history.append({"epoch":epoch+1,**val})
        if val["loss"]<best_loss:
            best_loss=val["loss"]
            best={k:v.detach().cpu().clone() for k,v in net.state_dict().items()}
    net.load_state_dict(best)
    result={"dataset":"synthetic raster fixtures only","device":str(device),"seed":seed,
            "split":{"train":train_ids,"validation":val_ids,"test":test_ids},
            "validation":history,"test":score(net,loaders[2],device)}
    out=Path(output)
    out.mkdir(parents=True,exist_ok=True)
    torch.save(best,out/"weights.pt")
    (out/"metrics.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--epochs",type=int,default=5)
    p.add_argument("--seed",type=int,default=42)
    p.add_argument("--device",choices=["auto","cpu","cuda"],default="auto")
    p.add_argument("--output",default="artifacts/cnn")
    a=p.parse_args()
    print(json.dumps(train(a.epochs,a.seed,a.device,a.output),indent=2))


if __name__=="__main__":
    main()
