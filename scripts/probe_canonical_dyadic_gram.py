"""New exact Gram on dense fixtures and the eight actual public observations."""
import argparse,json,time
from pathlib import Path
from vibeweights.social_canonical_ridge_reference import fit
from vibeweights.social_canonical_ridge_integer import fit_integer
from vibeweights.social_canonical_ridge_dyadic import fit_dyadic
from vibeweights.dialogue_learning import pin
from probe_canonical_dense_ridge import rows
from probe_canonical_publication_ridge import inspect,WORLDS

DENSE_PIN="d08917532a39cd4e3fe50d613b95334a9de23a1d357ee7c3d7d1728808f161e5"
PUBLIC_PIN="628559873f2b25bf5aa28e3a5f9051fa90d9cd928ae4e13876b017a93cf0a0e2"

def dump(p,r):p.write_bytes((json.dumps(r,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("utf-8"))

def main():
    p=argparse.ArgumentParser()
    for k in WORLDS:p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False)
    material=[];timing=[]
    for n,width in [(2,82),(8,82),(16,130),(32,130),(48,130)]:
        x=rows(n,width,669+n);args=(x[-1],list(reversed(x[:-1])))
        values={};times={}
        for name,op in [("rational",fit),("integer",fit_integer),("dyadic",fit_dyadic)]:
            start=time.perf_counter();values[name]=op(*args);times[name]=time.perf_counter()-start
        if not values["rational"]==values["integer"]==values["dyadic"]:raise ValueError("exact full receipt mismatch")
        b=values["dyadic"]
        material.append(dict(rows=n,width=width,input_sha256=pin(x),receipt=b[1],weights=b[0]))
        timing.append(dict(rows=n,width=width,seconds=times))
    if pin(material)!=DENSE_PIN:raise ValueError("exact original dense material identity")
    public=[];public_timing=[]
    for k in WORLDS:
        x,d=inspect(getattr(a,k),k,fit_operator=fit_dyadic)
        public.extend(x);public_timing.extend(d)
    if pin(public)!=PUBLIC_PIN:raise ValueError("exact original eight actual public material identities")
    dump(a.output/"material.json",dict(contract="dev670-exact-dyadic-gram-v1",dense=material,dense_sha256=pin(material),
        public=public,public_sha256=pin(public),admission=False))
    dump(a.output/"timing.json",dict(dense=timing,public=public_timing,held_used=False,admission=False))
if __name__=="__main__":main()
