"""Learning Lab 02 continuation on fresh authorized synthetic evidence."""
import argparse,hashlib,json
from pathlib import Path
from vibeweights.dialogue_learning import require
from probe_native_bootstrap_comparison import load_candidate,model_hash
from probe_native_private_observation_reception import PARENT,setup
from probe_scoped_causal_learning import generate
from lab02_numbers import WORLDS, ARMS, cases

CONTRACT = "lab02-continuation-v1"

def run(world,expected=None):
    m,t,info=load_candidate("phi",offline=True,expected=expected)
    require(model_hash(m)==PARENT==info["state_sha256"],"exact frozen Phi parent")
    rows = []
    for level, base, target in cases(world):
        if level not in ("5-infer", "6-law"):
            continue
        for arm, suffix in ARMS.items():
            text = base + "\n" + suffix
            a = generate(m, t, info, text, limit=96)
            rows.append(dict(level=level, arm=arm, prompt=text, target=str(target), answer=a))
    require(model_hash(m) == PARENT, "unchanged native parent")
    return dict(contract=CONTRACT, world=world, source=info, rows=rows,
                native_calls=len(rows), training_steps=0, admission=False)

def dump(p,v):p.write_bytes((json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--phase",choices=("download-model","run","cold"),required=True)
    p.add_argument("--world",choices=WORLDS);p.add_argument("--output",type=Path);a=p.parse_args()
    setup()
    if a.phase=="download-model":load_candidate("phi")
    elif a.phase=="run":
        a.output.mkdir(parents=True,exist_ok=False);dump(a.output/"report.json",run(a.world))
    else:
        f=a.output/"report.json";old=json.loads(f.read_bytes());new=run(a.world,old["source"])
        require(new==old,"independent actual native cold")
        dump(a.output/"cold.json",dict(status="COLD_EXACT",report_sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
            native_calls=new["native_calls"],native_outputs_regenerated=True,admission=False))


