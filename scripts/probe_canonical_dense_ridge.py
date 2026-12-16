"""Deterministic dense stress comparison; synthetic fixtures, no native semantic claim."""
import argparse,hashlib,json,random,time
from pathlib import Path
from vibeweights.social_canonical_ridge_reference import fit
from vibeweights.social_canonical_ridge_integer import fit_integer
from vibeweights.dialogue_learning import pin

def rows(n,width,seed):
    rng=random.Random(seed)
    return [([rng.randrange(-8192,8193)/2**rng.randrange(17,21) for _ in range(width)],
             (-1.,0.,1.)[i%3]) for i in range(n)]

def run(output):
    output.mkdir(parents=True,exist_ok=False)
    material=[];timing=[]
    for n,width in [(2,82),(8,82),(16,130),(32,130),(48,130)]:
        x=rows(n,width,669+n);history=list(reversed(x[:-1]))
        start=time.perf_counter();a=fit(x[-1],history);ref=time.perf_counter()-start
        start=time.perf_counter();b=fit_integer(x[-1],history);fast=time.perf_counter()-start
        if a!=b:raise ValueError("exact solver receipt mismatch")
        material.append(dict(rows=n,width=width,input_sha256=pin(x),receipt=b[1],weights=b[0]))
        timing.append(dict(rows=n,width=width,reference_seconds=ref,integer_seconds=fast,
                           speedup=ref/fast if fast>0 else None))
    for name,obj in [("material.json",dict(contract="dev669-exact-dense-ridge-v1",cases=material,material_sha256=pin(material),admission=False)),
                     ("timing.json",dict(cases=timing,synthetic_only=True,actual_native_training=False,admission=False))]:
        (output/name).write_bytes((json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);run(p.parse_args().output)
