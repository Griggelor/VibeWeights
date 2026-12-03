"""Export deterministic R1 public fixture and evaluator audit (no training)."""
import argparse
import json
from pathlib import Path
from vibeweights.reachability_protocol import generate,audit

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    data=generate();report=audit(data)
    for name,value in (("fixtures",data),("report",report)):
        (a.output/(name+".json")).write_text(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2))
if __name__=="__main__":main()
