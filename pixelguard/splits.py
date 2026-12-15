"""Group-based partitioning; independent groups are the sampling unit."""
from random import Random


def partition(groups,seed=42):
    unique=sorted(set(groups))
    if len(unique)<10:
        raise ValueError("at least ten independent groups required")
    Random(seed).shuffle(unique)
    n=len(unique)
    # 50/15/15/20; no group appears twice.
    cut=(n//2,n//2+max(1,int(n*.15)),n//2+2*max(1,int(n*.15)))
    return {name:tuple(unique[a:b]) for name,a,b in
            zip(("train","validation","calibration","test"),(0,*cut),(*cut,n))}


def group_calibrate(rows,alpha=.1):
    """Maximum nonconformity per group; simultaneous within-group coverage
    requires exchangeable complete groups, not exchangeable individual frames.
    """
    from math import ceil
    from .calibration import validate
    if not 0<alpha<1:
        raise ValueError("invalid alpha")
    maxima={}
    for group,p,y in rows:
        p=validate(p)
        if type(y) is not bool:
            raise ValueError("expected Boolean label")
        maxima[group]=max(maxima.get(group,0),1-p if y else p)
    if not maxima:
        raise ValueError("empty calibration groups")
    scores=sorted(maxima.values())
    k=ceil((len(scores)+1)*(1-alpha))
    return scores[k-1] if k<=len(scores) else 1.0
