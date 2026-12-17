"""Deterministic tiny synthetic FSA control; no trained source material."""
import argparse,json
from pathlib import Path
import numpy as np
from vibeweights.fsa_reference import conditional_gram,kl,interactions,reversion
def run():
    # Small high-sensitivity coordinate carries only 1/100 of squared update.
    z=np.array([.2,-.2,0.]);j=np.array([[12.,.1,0.],[-12.,0.,.1],[0.,-.1,-.1]])
    g=conditional_gram(z,j);d=np.array([.01,.07,.07])
    full=kl(z,z+j@d);rows=[]
    for mode in ("sensitivity","saliency","random"):
        for e in (.01,.03,.1):
            r=reversion(d,np.diag(g),e,mode=mode,seed=7)
            c=r["candidate"];s=d*r["matched_scale"]
            rows.append(dict(mode=mode,budget=e,achieved=r["fraction"],indices=r["indices"],
                kl_full=full,kl_reversion=kl(z,z+j@c),kl_scaling=kl(z,z+j@s),
                predicted_reversion=float(.5*c@g@c),predicted_scaling=float(.5*s@g@s)))
    return dict(contract="fsa0-tiny-reference-v1",gram=g.tolist(),rows=rows,synthetic_only=True,admission=False)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True)
    p.parse_args().output.write_bytes((json.dumps(run(),sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
