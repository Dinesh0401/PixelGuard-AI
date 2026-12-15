"""Metrics that account for review decisions rather than hiding them."""
from dataclasses import dataclass
from math import isfinite
from statistics import median
from collections import Counter


@dataclass(frozen=True)
class Observation:
    truth: bool
    prediction: bool | None
    latency_ms: float = 0.0

    def __post_init__(self):
        if type(self.truth) is not bool or (self.prediction is not None and type(self.prediction) is not bool):
            raise ValueError("expected Boolean truth and Boolean or None prediction")
        if not isfinite(self.latency_ms) or self.latency_ms < 0:
            raise ValueError("latency must be finite and nonnegative")


def ratio(a,b):
    return a/b if b else None


def summarize(rows):
    rows=list(rows)
    if not rows:
        raise ValueError("empty evaluation")
    c=Counter()
    for row in rows:
        t,p=row.truth,row.prediction
        c["review_positive" if t else "review_negative" if p is None else "tn"] += 0
        key=("review_positive" if t else "review_negative") if p is None else (
            "tp" if t and p else "fp" if p else "fn" if t else "tn")
        c[key]+=1
    keys=("tp","fp","tn","fn","review_positive","review_negative")
    tp,fp,tn,fn,rp,rn=(c[k] for k in keys)
    times=sorted(r.latency_ms for r in rows)
    # Nearest-rank p95, no extrapolation.
    p95=times[(95*len(times)+99)//100-1]
    return {**{k:c[k] for k in keys},"samples":len(rows),
            "coverage":ratio(tp+fp+tn+fn,len(rows)),
            "precision":ratio(tp,tp+fp),
            "recall":ratio(tp,tp+fn+rp),
            "f1":ratio(2*tp,2*tp+fp+fn+rp),
            "false_alert_rate":ratio(fp,fp+tn+rn),
            "selective_risk":ratio(fp+fn,tp+fp+tn+fn),
            "review_rate":ratio(rp+rn,len(rows)),
            "p50_ms":median(times),"p95_ms":p95}
