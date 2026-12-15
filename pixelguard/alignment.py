"""Small translation search; not scale, rotation, or semantic correspondence."""
import numpy as np
from PIL import Image, ImageOps

def canvas(image,size=96):
    fitted=ImageOps.contain(image.convert("L"),(size,size),Image.Resampling.BILINEAR)
    a=np.zeros((size,size),dtype=np.float32)
    m=np.zeros_like(a,dtype=bool)
    y=(size-fitted.height)//2
    x=(size-fitted.width)//2
    a[y:y+fitted.height,x:x+fitted.width]=np.asarray(fitted,dtype=np.float32)/255
    m[y:y+fitted.height,x:x+fitted.width]=True
    return a,m

def align(a,ma,b,mb,radius=3):
    if a.shape!=b.shape or ma.shape!=a.shape or mb.shape!=b.shape or a.ndim!=2:
        raise ValueError("expected equally shaped grayscale arrays and masks")
    h,w=a.shape
    if not isinstance(radius,int) or not 0<=radius<min(h,w):
        raise ValueError("invalid translation radius")
    best=None
    for dy in range(-radius,radius+1):
        for dx in range(-radius,radius+1):
            ay=slice(max(0,dy),min(h,h+dy)); by=slice(max(0,-dy),min(h,h-dy))
            ax=slice(max(0,dx),min(w,w+dx)); bx=slice(max(0,-dx),min(w,w-dx))
            valid=ma[ay,ax]&mb[by,bx]
            overlap=valid.sum()/max(1,int(ma.sum()),int(mb.sum()))
            if overlap<.5:
                continue
            diff=np.abs(a[ay,ax]-b[by,bx])[valid]
            # Penalize lost evidence and prefer small shifts on ties.
            cost=float(diff.mean())+.2*(1-overlap)
            key=(cost,abs(dx)+abs(dy),dy,dx)
            if best is None or key<best[0]:
                best=(key,dx,dy,float(overlap),diff)
    return best

def features(a,b):
    aa,ma=canvas(a); bb,mb=canvas(b)
    result=align(aa,ma,bb,mb)
    valid=ma&mb
    native=np.abs(aa-bb)[valid]
    if result is None:
        aligned=np.array([1.]); dx=dy=0; overlap=0.
    else:
        _,dx,dy,overlap,aligned=result
    def describe(d):
        if not len(d):
            return [1.]*5
        return [float(d.mean()),float(d.std()),float(np.quantile(d,.9)),
                float((d>.1).mean()),float((d>.3).mean())]
    # Global edges add a weak structural cue; no localization claim.
    def edge(im,m):
        v=np.abs(np.diff(im,axis=0))[m[1:]&m[:-1]]
        h=np.abs(np.diff(im,axis=1))[m[:,1:]&m[:,:-1]]
        return float(np.concatenate((v,h)).mean()) if len(v)+len(h) else 0.
    return np.array(describe(native)+describe(aligned)+[abs(dx)/3,abs(dy)/3,overlap,
                    abs(edge(aa,ma)-edge(bb,mb)),abs(ma.mean()-mb.mean())],dtype=float)
