"""Research-only promotion screen, not a production safety certification."""
import argparse
import json
from math import isfinite
from pathlib import Path

# Engineering defaults, chosen after the first exploratory experiment.
# Freeze and justify on development data before any future blind test.
LIMITS={"coverage":(.70,True),"recall":(.80,True),
        "false_alert_rate":(.05,False),"selective_risk":(.05,False)}


def assess(metrics):
    checks={}
    for key,(limit,minimum) in LIMITS.items():
        value=metrics.get(key)
        valid=type(value) in (int,float) and isfinite(value) and 0<=value<=1
        passed=valid and (value>=limit if minimum else value<=limit)
        checks[key]={"value":value,"limit":limit,"direction":"min" if minimum else "max",
                     "passed":passed}
    return {"eligible_for_further_validation":all(c["passed"] for c in checks.values()),
            "checks":checks,"production_approved":False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("metrics")
    p.add_argument("--method",default="selective")
    a=p.parse_args()
    data=json.loads(Path(a.metrics).read_text(encoding="utf-8"))
    result=assess(data["metrics"][a.method])
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    main()
