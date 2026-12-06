"""Preregister independent mixed six-owner assimilation cohort.

Old families use existing paired counterfactual generator; new family uses
independent teacher/checker with balanced previous-answer combinations.
No native inference, candidate tuning or owner selection.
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
from probe_graph_serial_second_readout import cohorts
from probe_graph_serial_persistent_revision import load
from probe_graph_serial_selection_readback import require,oracle_for
from vibeweights.majority_curriculum import label

PHASES=("practice","held")
CONTRACT="serial-six-assimilation-cohort-v1"

def prepare(second):
    prior,excluded=cohorts(second);seen=set(excluded)
    seen.update(r["structure"] for rows in prior.values() for r in rows)
    require(len(seen)==8506,"six cohort exact prior exclusion")
    base=sorted(seen);raw={};data={}
    for i,phase in enumerate(PHASES):
        layout=PRACTICE if phase=="practice" else LAYOUT
        rows=draw_rows(seen,layout,seed=216101+i,max_payload=126)
        audit_rows(rows,seen,layout);seen.update(r["structure"] for r in rows)
        old=transport(rows,216201+i)
        # Reuse predeclared balanced generator; exclusions include every
        # dev213 structure, so its earlier deterministic outputs are skipped.
        new=generate(seen,"teacher" if phase=="practice" else "held")
        raw[phase]={"old":rows,"new":new}
        mixed=old+[{"payload":r["payload"],"family":"24","expected":float(2*r["expected"]-1),
                    "structure":r["structure"]} for r in new]
        mixed.extend({"payload":[tag,216000+i*100+j],"family":"opaque","expected":None,"structure":None}
                     for j,tag in enumerate(KNOWN_OPAQUE))
        random.Random(216301+i).shuffle(mixed);data[phase]=mixed
    audit(raw,data,base)
    return raw,data,base

def audit(raw,data,excluded):
    require(len(excluded)==len(set(excluded))==8506 and set(raw)==set(data)==set(PHASES),"six cohort exact partitions")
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
    require(len(seen)==8698,"six cohort 192 new structures")

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--second",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();raw,data,excluded=prepare(a.second)
    pins={"contract":CONTRACT,"status":"PREPARED","excluded_count":8506,"new_structures":192,
          "excluded_sha256":_hash(excluded),"raw_sha256":_hash(raw),"data_sha256":_hash(data),
          "practice_cases":104,"held_cases":104,"native_episodes":0,"admission_authorized":False}
    a.output.mkdir(parents=True,exist_ok=False)
    for name,value in (("excluded",excluded),("raw",raw),("data",data),("pins",pins)):_write(a.output/(name+".json"),value)
    print(json.dumps(pins,indent=2))

if __name__=="__main__":main()
