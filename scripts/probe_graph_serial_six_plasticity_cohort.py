"""dev219 preregister fresh paired plasticity versus frozen retention.
Exclude every prior dev216 structure; no native inference or tuning.
"""
import argparse,json,random
from pathlib import Path
from collections import Counter
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.majority_curriculum import draw_rows,audit_rows
from vibeweights.reachability_protocol import decode,structural_signature
from vibeweights.serial_second_skill import checker,teacher
from probe_graph_serial_persistent_plasticity import PRACTICE,LAYOUT,transport,KNOWN_OPAQUE
from probe_graph_serial_second_skill import generate
from probe_graph_serial_six_cohort import audit as audit_prior
from probe_graph_serial_second_readout import cohorts
from probe_graph_serial_persistent_revision import load
from probe_graph_serial_selection_readback import require,oracle_for
from vibeweights.majority_curriculum import label

PHASES=("practice","held")
CONTRACT="serial-six-fresh-plasticity-cohort-v1"
PRIOR="2de4f027e6040737135e2c78fd4e9c26be33cd43051cef5b0eb8c495d433e300"

def exclusion(second,prior):
    data,excluded=cohorts(second);seen=set(excluded)
    seen.update(r["structure"] for rows in data.values() for r in rows)
    require(len(seen)==8506,"six plasticity exact second skill exclusion")
    raw=load(prior,"raw.json");mixed=load(prior,"data.json");pins=load(prior,"pins.json")
    base=load(prior,"excluded.json")
    require(base==sorted(seen) and pins["data_sha256"]==PRIOR==_hash(mixed)
            and pins["raw_sha256"]==_hash(raw) and pins["excluded_sha256"]==_hash(base),
            "six plasticity exact dev216 cohort")
    audit_prior(raw,mixed,base)
    seen.update(r["structure"] for rows in mixed.values() for r in rows if r["structure"] is not None)
    require(len(seen)==8698,"six plasticity complete historical exclusion")
    return seen

def prepare(second,prior):
    seen=exclusion(second,prior)
    base=sorted(seen);raw={};data={}
    for i,phase in enumerate(PHASES):
        layout=PRACTICE if phase=="practice" else LAYOUT
        rows=draw_rows(seen,layout,seed=219101+i,max_payload=126)
        audit_rows(rows,seen,layout);seen.update(r["structure"] for r in rows)
        old=transport(rows,219201+i)
        # Reuse predeclared balanced generator; exclusions include every
        # dev213 structure, so its earlier deterministic outputs are skipped.
        new=generate(seen,"teacher" if phase=="practice" else "held")
        raw[phase]={"old":rows,"new":new}
        mixed=old+[{"payload":r["payload"],"family":"24","expected":float(2*r["expected"]-1),
                    "structure":r["structure"]} for r in new]
        mixed.extend({"payload":[tag,219000+i*100+j],"family":"opaque","expected":None,"structure":None}
                     for j,tag in enumerate(KNOWN_OPAQUE))
        random.Random(219301+i).shuffle(mixed);data[phase]=mixed
    audit(raw,data,base)
    return raw,data,base

def audit(raw,data,excluded):
    require(len(excluded)==len(set(excluded))==8698 and set(raw)==set(data)==set(PHASES),"six cohort exact partitions")
    seen=set(excluded);payloads=set()
    for phase in PHASES:
        layout=PRACTICE if phase=="practice" else LAYOUT
        audit_rows(raw[phase]["old"],seen,layout)
        counts=Counter()
        for r in data[phase]:
            p=r["payload"];f=r["family"];sig=r["structure"];pin=_hash(p)
            require(pin not in payloads,"six cohort unique payload");payloads.add(pin)
            if f=="opaque":
                require(sig is None and r["expected"] is None and len(p)==2 and p[0] in KNOWN_OPAQUE,"six cohort opaque")
                counts[f,p[0]]+=1;continue
            require(f in ("21","22","23","24") and p[0]==int(f) and sig==structural_signature(*decode(p[1:])[:2])
                    and sig not in seen,"six cohort disjoint structures");seen.add(sig)
            if f=="24":
                y=teacher(p);require(y in (0,1) and checker(p,y) and not checker(p,1-y),"six cohort independent new truth")
                expected=float(2*y-1)
            else:expected=float(2*label(p[1:])[0]-1) if f=="23" else oracle_for(p)[1]
            require(expected==r["expected"],"six cohort independent old/new label")
            counts[f,expected]+=1
        wanted=Counter({(f,y):8 for f in ("21","22","23") for y in (-1.,1.)})
        wanted.update({("24",y):24 for y in (-1.,1.)});wanted.update(Counter(("opaque",x) for x in KNOWN_OPAQUE))
        require(counts==wanted and len(data[phase])==104,"six cohort exact balanced families")
    require(len(seen)==8890,"six cohort 192 new structures")

def read_plan(root,second,prior):
    raw=load(root,"raw.json");data=load(root,"data.json");excluded=load(root,"excluded.json");pins=load(root,"pins.json")
    require(excluded==sorted(exclusion(second,prior)) and pins=={
            "contract":CONTRACT,"status":"PREPARED","excluded_count":8698,"new_structures":192,
            "excluded_sha256":_hash(excluded),"raw_sha256":_hash(raw),"data_sha256":_hash(data),
            "practice_cases":104,"held_cases":104,"native_episodes":0,"admission_authorized":False,
            "arms":["plastic","frozen"],"prior_cohort_sha256":PRIOR},"six plasticity exact independent cohort")
    audit(raw,data,excluded)
    return data,pins


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--second",type=Path,required=True);p.add_argument("--prior",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();raw,data,excluded=prepare(a.second,a.prior)
    pins={"contract":CONTRACT,"status":"PREPARED","excluded_count":8698,"new_structures":192,
          "excluded_sha256":_hash(excluded),"raw_sha256":_hash(raw),"data_sha256":_hash(data),
          "practice_cases":104,"held_cases":104,"native_episodes":0,"admission_authorized":False,"arms":["plastic","frozen"],"prior_cohort_sha256":PRIOR}
    a.output.mkdir(parents=True,exist_ok=False)
    for name,value in (("excluded",excluded),("raw",raw),("data",data),("pins",pins)):_write(a.output/(name+".json"),value)
    print(json.dumps(pins,indent=2))

if __name__=="__main__":main()
