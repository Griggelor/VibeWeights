"""Export new degree-matched counterfactual development fixtures."""
import argparse
import json
from pathlib import Path
from vibeweights.reachability_counterfactual import generate,audit

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,required=True)
    root=p.parse_args().output;root.mkdir(parents=True,exist_ok=False)
    data=generate();report=audit(data)
    for name,value in (("fixtures",data),("report",report)):
        (root/(name+".json")).write_text(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2))
if __name__=="__main__":main()
