"""Scenario analysis over observed triage decisions; costs are user assumptions."""
import argparse
import json
import math
from pathlib import Path

def expected_cost(metrics, false_alert_cost=1.0, missed_defect_cost=10.0,
                  review_cost=0.5, reviewer_sensitivity=1.0, reviewer_specificity=1.0):
    costs=(false_alert_cost,missed_defect_cost,review_cost)
    if any(not math.isfinite(v) or v<0 for v in costs):
        raise ValueError("costs must be finite and nonnegative")
    if any(not 0<=v<=1 for v in (reviewer_sensitivity,reviewer_specificity)):
        raise ValueError("reviewer rates must be in [0,1]")
    keys=("tp","fp","tn","fn","review_positive","review_negative")
    counts={k:metrics[k] for k in keys}
    if any(type(v) is not int or v<0 for v in counts.values()):
        raise ValueError("confusion counts must be nonnegative integers")
    n=sum(counts.values())
    if not n:
        raise ValueError("empty evaluation")
    rp,rn=counts["review_positive"],counts["review_negative"]
    fp=counts["fp"]+rn*(1-reviewer_specificity)
    fn=counts["fn"]+rp*(1-reviewer_sensitivity)
    total=fp*false_alert_cost+fn*missed_defect_cost+(rp+rn)*review_cost
    return {"samples":n,"expected_false_alerts_after_review":fp,
            "expected_missed_defects_after_review":fn,"reviews":rp+rn,
            "expected_total_cost":total,"expected_cost_per_pair":total/n}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("metrics")
    p.add_argument("--false-alert-cost",type=float,default=1)
    p.add_argument("--missed-defect-cost",type=float,default=10)
    p.add_argument("--review-cost",type=float,default=.5)
    p.add_argument("--reviewer-sensitivity",type=float,default=1)
    p.add_argument("--reviewer-specificity",type=float,default=1)
    a=p.parse_args()
    metrics=json.loads(Path(a.metrics).read_text())["metrics"]
    assumptions={k:v for k,v in vars(a).items() if k!="metrics"}
    print(json.dumps({"scope":"hypothetical costs, not measured reviewer performance","assumptions":assumptions,
                      "results":{k:expected_cost(v,**assumptions) for k,v in metrics.items()}},indent=2))

if __name__=="__main__":
    main()
