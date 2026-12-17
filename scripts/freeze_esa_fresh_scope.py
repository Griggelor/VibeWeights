import argparse,json
from pathlib import Path
from vibeweights.esa_fresh_scope_protocol import TASKS,manifest
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False)
    for t in TASKS:
        (a.output/(t+".json")).write_bytes((json.dumps(manifest(t),sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
