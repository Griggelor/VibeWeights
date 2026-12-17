import argparse,json
from pathlib import Path
from vibeweights.lgm_pareto import study
p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args()
a.output.write_text(json.dumps(dict(contract="lgm-pareto-v1",synthetic=True,selection=False,rows=study()),sort_keys=True,indent=2,allow_nan=False),encoding="utf-8")
