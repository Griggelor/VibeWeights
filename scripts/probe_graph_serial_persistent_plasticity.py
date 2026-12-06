"""dev210: preregister fresh paired plasticity/retention evaluation.

Generate new disjoint practice/held graphs before any native measurement.
The future two arms use identical measured dev208 baselines; dev209 repeated
diagnostics are technical evidence, not inputs to this scientific experiment.
No new material, no owner selection override, no learning on held rows.
"""
import argparse,json,random
from collections import Counter
from pathlib import Path

from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.majority_curriculum import draw_rows,audit_rows,label
from vibeweights.reachability_protocol import decode,structural_signature
from probe_graph_serial_persistent_retention import read_cohorts,PHASES,transport,LAYOUT,KNOWN_OPAQUE,scientific,summarize
from probe_graph_serial_persistent_revision import load
from probe_graph_serial_selection_readback import require,oracle_for

PREVIOUS="e6e13bc4fedf55bfe497f37024e634210e0cf3278f5baddef0f05b7831df91aa"
PRACTICE=(("practice",8,6),("practice",9,6),("practice",10,6),("structure_ood",9,6))
SPLITS=("practice","held")
FAMILIES=("21","22","23","opaque")
ARMS=("plastic","frozen")
SEEDS={"practice":(210101,210201,210301),"held":(210102,210202,210302)}


def prior_exclusion(root):
    cohorts,pins=read_cohorts(root)
    require(pins["cohorts_sha256"]==PREVIOUS,"plasticity exact measured dev207 cohort")
    seen=set(load(root,"excluded.json"))
    for phase in PHASES:
        for r in cohorts[phase]:
            if r["structure"] is None:continue
            sig=structural_signature(*decode(r["payload"][1:])[:2])
            require(sig==r["structure"] and sig not in seen,"plasticity prior overlap")
            seen.add(sig)
    require(len(seen)==8298,"plasticity exact prior structural exclusion")
    return seen


def make_data(raw,phase):
    _,transport_seed,shuffle_seed=SEEDS[phase]
    data=transport(raw,transport_seed)
    data.extend({"payload":[tag,210000+100*SPLITS.index(phase)+j],"expected":None,"family":"opaque","structure":None}
                for j,tag in enumerate(KNOWN_OPAQUE))
    random.Random(shuffle_seed).shuffle(data)
    return data


def audit_plan(raw,data,excluded):
    require(len(excluded)==8298 and set(raw)==set(data)==set(SPLITS),"plasticity exact exclusions and splits")
    seen=set(excluded);payloads=set()
    for phase,layout,n in (("practice",PRACTICE,56),("held",LAYOUT,56)):
        audit_rows(raw[phase],seen,layout)
        require(data[phase]==make_data(raw[phase],phase) and len(data[phase])==n,"plasticity exact matched-pair transport")
        counts=Counter()
        for row in data[phase]:
            p=row["payload"];f=row["family"];sig=row["structure"];digest=_hash(p)
            require(digest not in payloads,"plasticity duplicate payload");payloads.add(digest)
            if f=="opaque":
                require(sig is None and row["expected"] is None and len(p)==2 and p[0] in KNOWN_OPAQUE,"plasticity opaque transport")
                counts[f,p[0]]+=1
                continue
            require(f in FAMILIES[:3] and p[0]==int(f) and sig==structural_signature(*decode(p[1:])[:2])
                    and sig not in seen,"plasticity disjoint new structure")
            seen.add(sig)
            expected=float(2*label(p[1:])[0]-1) if f=="23" else oracle_for(p)[1]
            require(expected==row["expected"],"plasticity independent label")
            counts[f,expected]+=1
        wanted=Counter({(f,y):8 for f in FAMILIES[:3] for y in (-1.,1.)})
        wanted.update(Counter(("opaque",x) for x in KNOWN_OPAQUE))
        require(counts==wanted,"plasticity balanced family/label allocation")
    require(len(seen)==8394,"plasticity exact 96 novel graph structures")


def prepare(a):
    exclusion=sorted(prior_exclusion(a.prior));seen=set(exclusion)
    raw={};data={}
    for phase,layout in (("practice",PRACTICE),("held",LAYOUT)):
        raw[phase]=draw_rows(seen,layout,seed=SEEDS[phase][0],max_payload=126)
        audit_rows(raw[phase],seen,layout)
        seen.update(r["structure"] for r in raw[phase])
        data[phase]=make_data(raw[phase],phase)
    audit_plan(raw,data,exclusion)
    pins={"contract":"persistent-fresh-plasticity-cohort-v1","prior_cohort_sha256":PREVIOUS,
          "excluded_count":8298,"excluded_sha256":_hash(exclusion),"new_structures":96,
          "raw_sha256":_hash(raw),"data_sha256":_hash(data),"practice_cases":56,"held_cases":56,
          "arms":list(ARMS),"scientific_objective":"retention-under-local-plasticity-vs-frozen-control",
          "superiority_required":False}
    a.output.mkdir(parents=True,exist_ok=False)
    for name,value in (("excluded",exclusion),("raw",raw),("data",data),("pins",pins)):
        _write(a.output/(name+".json"),value)
    print(json.dumps(pins,indent=2))


def read_plan(root,prior):
    pins=load(root,"pins.json");excluded=load(root,"excluded.json");raw=load(root,"raw.json");data=load(root,"data.json")
    require(excluded==sorted(prior_exclusion(prior)) and pins=={
        "contract":"persistent-fresh-plasticity-cohort-v1","prior_cohort_sha256":PREVIOUS,
        "excluded_count":8298,"excluded_sha256":_hash(excluded),"new_structures":96,
        "raw_sha256":_hash(raw),"data_sha256":_hash(data),"practice_cases":56,"held_cases":56,
        "arms":list(ARMS),"scientific_objective":"retention-under-local-plasticity-vs-frozen-control",
        "superiority_required":False},"plasticity independently pinned cohort")
    audit_plan(raw,data,excluded)
    return data,pins


def schedule_rows(data,arm):
    require(arm in ARMS,"plasticity exact paired arm")
    return [{"episode":f"dev210-{phase}-{i}","payload":r["payload"],
             "learn":arm=="plastic" and phase=="practice","seed":210400+100*SPLITS.index(phase)+i}
            for phase in SPLITS for i,r in enumerate(data[phase])]


def compare_pair(plastic,frozen):
    """Report separate technical completion, strict competence and paired differences.

    The hypothesis is retention, not improvement of a saturated competence.
    Report an actual negative rather than tuning the holdout or thresholds.
    """
    require(set(plastic)==set(frozen)==set(SPLITS),"plasticity matched phases")
    result={};science={}
    for phase in SPLITS:
        a,b=plastic[phase],frozen[phase]
        require(len(a)==len(b)==56 and all((x["episode"],x["family"],x["structure"],x["expected"])==
                (y["episode"],y["family"],y["structure"],y["expected"]) for x,y in zip(a,b)),
                "plasticity exact paired cases")
        require(all(not r["updates"] for r in b) and
                (phase=="practice" or all(not r["updates"] for r in a)),"plasticity frozen controls")
        sa,sb=summarize(a),summarize(b)
        correct=lambda r:r["released"]==([r["expected"]] if r["expected"] is not None else None)
        result[phase]={"plastic":sa,"frozen":sb,"paired":{
            "both_correct":sum(correct(x) and correct(y) for x,y in zip(a,b)),
            "plastic_only":sum(correct(x) and not correct(y) for x,y in zip(a,b)),
            "frozen_only":sum(correct(y) and not correct(x) for x,y in zip(a,b)),
            "both_wrong":sum(not correct(x) and not correct(y) for x,y in zip(a,b))},
            "new_head_updates":sum(len(r["updates"]) for r in a),
            "work_delta":{k:sum(r["actual"][k] for r in a)-sum(r["actual"][k] for r in b) for k in a[0]["actual"]}}
        if phase=="held":
            science={"plastic":scientific(sa),"frozen":scientific(sb),
                     "no_frozen_only_correct":result[phase]["paired"]["frozen_only"]==0}
    return result,science


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--prior",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();prepare(a)

if __name__=="__main__":main()
