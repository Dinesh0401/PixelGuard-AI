"""Split-conformal prediction sets for pre-trained binary probability scores.

Marginal coverage assumes exchangeable calibration and test samples.
Not a guarantee of defect recall or conditional coverage.
"""
from math import ceil,isfinite


def validate(p):
    if not isfinite(p) or not 0<=p<=1:
        raise ValueError("probability must lie in [0,1]")
    return p


def calibrate(rows,alpha=0.1):
    if not 0<alpha<1:
        raise ValueError("alpha must lie in (0,1)")
    scores=[]
    for p,y in rows:
        p=validate(p)
        if type(y) is not bool:
            raise ValueError("label must be Boolean")
        scores.append(1-p if y else p)
    if not scores:
        raise ValueError("empty calibration set")
    scores.sort()
    rank=ceil((len(scores)+1)*(1-alpha))
    return scores[rank-1] if rank<=len(scores) else 1.0


def predict_set(p,q):
    p,q=validate(p),validate(q)
    return frozenset(y for y,s in ((False,p),(True,1-p)) if s<=q)


def decide(p,q):
    choices=predict_set(p,q)
    return next(iter(choices)) if len(choices)==1 else None
