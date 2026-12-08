"""Preregister matched target-distance pairs, not another count complement.

Actual dev219 cohort is audited against every historical exclusion. Each
new pair shares graph and source: the old 21–24 outputs AND reachability
answer are identical, yet the new shortest-distance parity differs.
No model loading, output inspection, skill claim or admission authority.
"""
import argparse,json,random
from collections import Counter,defaultdict
from pathlib import Path
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.reachability_protocol import (decode,encode,bfs_distances,bfs_oracle,closure_oracle,
    cyclic,structural_signature)
from vibeweights.majority_curriculum import label
from vibeweights.serial_second_skill import teacher as even_count,checker as check_even
from vibeweights.serial_shortest_skill import TAG,CONTRACT,teacher,checker,independent_distance
from probe_graph_serial_selection_readback import require,oracle_for
from probe_graph_serial_six_plasticity_cohort import read_plan
from probe_graph_serial_persistent_revision import load

PRIOR="f791141f8f6d705c082e3cebd2f9cb42fb67fd6d301c86c61c3e61ee58977cf6"
LAYOUT={"teacher":((10,False),(11,False)),
        "held":((12,False),(12,True))}
QUOTA=3
MAX_TRIES=60000


def old_answers(raw):
    a=oracle_for([21,*raw])[1];b=oracle_for([22,*raw])[1]
    c=float(2*label(raw)[0]-1)
    p=[24,*raw];y=even_count(p)
    require(check_even(p,y),"shortest task previous independent checker")
    d=float(2*y-1);q=bfs_oracle(raw)
    require(q==closure_oracle(raw) and d==-a,"shortest task old21/24 semantic complement")
    return {"21":a,"22":b,"23":c,"24":d,"reachability":q}


def exclusion(second,mixed,prior):
    data,pins=read_plan(prior,second,mixed)
    require(pins["data_sha256"]==PRIOR,"shortest task exact dev219 cohort")
    seen=set(load(prior,"excluded.json"));checked=0
    require(len(seen)==8698,"shortest task exact historical exclusion")
    for rows in data.values():
        for r in rows:
            if r["structure"] is None:continue
            raw=r["payload"][1:];sig=structural_signature(*decode(raw)[:2])
            require(sig==r["structure"] and sig not in seen,"shortest task historical graph identity")
            old_answers(raw);checked+=1;seen.add(sig)
    require(checked==192 and len(seen)==8890,"shortest task previous semantics and complete exclusion")
    return sorted(seen),checked


def sample_graph(rng,n,loop):
    order=list(range(n));rng.shuffle(order)
    density=rng.choice((.12,.16,.20,.24,.28,.32))
    possible=[(u,v) for u in order for v in order if u!=v] if loop else [(u,v) for i,u in enumerate(order) for v in order[i+1:]]
    e=tuple(sorted(x for x in possible if rng.random()<density))
    return e if 3<=len(e)<=61 and cyclic(n,e)==loop else None


def make_row(n,e,s,t,sig,pair_id,kind):
    raw=list(encode(n,e,s,t));p=[TAG,*raw]
    distance=bfs_distances(n,e,s).get(t);y=teacher(p)
    require(y in (0,1) and independent_distance(p)==distance and checker(p,y) and not checker(p,1-y),
            "shortest task independent label")
    return {"payload":p,"expected":y,"size":n,"cyclic":cyclic(n,e),"structure":sig,
            "pair_id":pair_id,"kind":kind,"distance":distance,"old_answers":old_answers(raw)}


def generate_pairs(seen,phase,*,seed_domain='dev221-shortest-pairs'):
    rows=[]
    for n,loop in LAYOUT[phase]:
        rng=random.Random(int(_hash([seed_domain,phase,n,loop])[:16],16))
        counts=Counter()
        for attempt in range(MAX_TRIES):
            if sum(counts.values())==4*QUOTA:break
            e=sample_graph(rng,n,loop)
            if e is None:continue
            options=[]
            for s in range(n):
                d=bfs_distances(n,e,s);k=(len(d)%2,int(2*len(d)>n))
                if counts[k]>=QUOTA:continue
                if phase=="teacher":
                    even=[t for t,v in d.items() if v==2]
                    odd=[t for t,v in d.items() if v==3]
                else:
                    even=[t for t,v in d.items() if v>=4 and v%2==0]
                    odd=[t for t,v in d.items() if v>=3 and v%2==1]
                if even and odd:options.append((s,k,even,odd))
            if not options:continue
            sig=structural_signature(n,e)
            if sig in seen:continue
            minimum=min(counts[k] for _,k,_,_ in options)
            s,k,even,odd=rng.choice([x for x in options if counts[x[1]]==minimum])
            targets=(rng.choice(even),rng.choice(odd))
            pid=_hash(sorted(_hash([TAG,*encode(n,e,s,t)]) for t in targets))
            pair=[make_row(n,e,s,t,sig,pid,"pair") for t in targets]
            require(pair[0]["old_answers"]==pair[1]["old_answers"] and pair[0]["expected"]==0 and pair[1]["expected"]==1,
                    "shortest task strict matched semantic independence")
            rows.extend(pair);seen.add(sig);counts[k]+=1
        require(counts==Counter({(p,m):QUOTA for p in (0,1) for m in (0,1)}),
                f"shortest task balanced pair generation exhausted {phase}/{n}/{loop}")
    return rows


def generate_controls(seen,*,seed_domain='dev221-shortest-unreachable'):
    rows=[]
    for n,loop in LAYOUT["held"]:
        rng=random.Random(int(_hash([seed_domain,n,loop])[:16],16))
        counts=Counter()
        for attempt in range(MAX_TRIES):
            if sum(counts.values())==4:break
            e=sample_graph(rng,n,loop)
            if e is None:continue
            options=[]
            for s in range(n):
                d=bfs_distances(n,e,s);k=(len(d)%2,int(2*len(d)>n))
                if not counts[k]:
                    options.extend((s,t,k) for t in range(n) if t not in d)
            if not options:continue
            sig=structural_signature(n,e)
            if sig in seen:continue
            s,t,k=rng.choice(options)
            rows.append(make_row(n,e,s,t,sig,None,"unreachable"));seen.add(sig);counts[k]+=1
        require(counts==Counter({(p,m):1 for p in (0,1) for m in (0,1)}),
                f"shortest task unreachable controls exhausted {n}/{loop}")
    return rows


def audit(data,excluded,*,expected_exclusions=8890):
    require(set(data)==set(LAYOUT) and len(excluded)==len(set(excluded))==expected_exclusions,
            "shortest task exact prior exclusion and partitions")
    seen=set(excluded);payloads=set()
    for phase in ("teacher","held"):
        groups=defaultdict(list);counts=Counter();controls=Counter()
        require(len(data[phase])==(48 if phase=="teacher" else 56),"shortest task exact phase size")
        for r in data[phase]:
            require(set(r)=={"payload","expected","size","cyclic","structure","pair_id","kind","distance","old_answers"},
                    "shortest task exact row schema")
            p=r["payload"];n,e,s,t=decode(p[1:]);sig=structural_signature(n,e)
            d=independent_distance(p);answers=old_answers(p[1:]);y=teacher(p);ph=_hash(p)
            require(p[0]==TAG and len(p)<=128 and (s,t) not in e and ph not in payloads
                    and sig not in seen and r["structure"]==sig and r["size"]==n and r["cyclic"]==cyclic(n,e)
                    and (n,r["cyclic"]) in LAYOUT[phase] and d==bfs_distances(n,e,s).get(t)==r["distance"]
                    and r["old_answers"]==answers and type(r["expected"]) is int and y==r["expected"]
                    and checker(p,y) and not checker(p,1-y),"shortest task independent audit")
            payloads.add(ph)
            k=(n,r["cyclic"],int(answers["21"]==1.),int(answers["23"]==1.))
            if r["kind"]=="unreachable":
                require(phase=="held" and d is None and r["pair_id"] is None and y==0 and answers["reachability"]==0,
                        "shortest task unreachable holdout control")
                controls[k]+=1;seen.add(sig)
            else:
                require(r["kind"]=="pair" and d is not None and answers["reachability"]==1
                        and (d in (2,3) if phase=="teacher" else (d>=3 and (d%2==1 or d>=4))),
                        "shortest task paired distance stratum")
                groups[r["pair_id"]].append((r,n,e,s,t,k))
        for pid,pair in groups.items():
            require(type(pid) is str and len(pair)==2,"shortest task exact pair size")
            a,b=pair;ra,rb=a[0],b[0];sig=ra["structure"]
            require(pid==_hash(sorted(_hash(x[0]["payload"]) for x in pair)) and a[1:4]==b[1:4]
                    and a[4]!=b[4] and a[5]==b[5] and sig==rb["structure"] and sig not in seen
                    and ra["old_answers"]==rb["old_answers"] and {ra["expected"],rb["expected"]}=={0,1},
                    "shortest task same graph/source opposite targets under identical old answers")
            seen.add(sig);counts[a[5]]+=1
        require(counts==Counter({(n,loop,p,m):QUOTA for n,loop in LAYOUT[phase] for p in (0,1) for m in (0,1)})
                and len(groups)==24,"shortest task exact balanced pairs")
        wanted=Counter({(n,loop,p,m):1 for n,loop in LAYOUT["held"] for p in (0,1) for m in (0,1)}) if phase=="held" else Counter()
        require(controls==wanted,"shortest task exact unreachable allocation")
    require(len(seen)==expected_exclusions+56 and len(payloads)==104,"shortest task exact 56 new structures and 104 distinct queries")


def prepare(second,mixed,prior):
    excluded,checked=exclusion(second,mixed,prior);seen=set(excluded)
    data={phase:generate_pairs(seen,phase) for phase in ("teacher","held")}
    data["held"].extend(generate_controls(seen))
    for phase,seed in (("teacher",221101),("held",221102)):random.Random(seed).shuffle(data[phase])
    audit(data,excluded)
    pins={"contract":CONTRACT,"status":"PREPARED","proposed_symbol":TAG,"excluded_count":8890,
          "new_structures":56,"teacher_cases":48,"held_cases":56,"teacher_pairs":24,"held_pairs":24,
          "unreachable_held_controls":8,"old21_24_complement_checked":checked,
          "identical_old_answer_pairs":48,"excluded_sha256":_hash(excluded),
          "teacher_sha256":_hash(data["teacher"]),"held_sha256":_hash(data["held"]),
          "data_sha256":_hash(data),"prior_cohort_sha256":PRIOR,
          "native_episodes":0,"learning_authorized":False,"admission_authorized":False}
    return data,excluded,pins


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("second","mixed","prior","output"):p.add_argument("--"+n,type=Path,required=True)
    a=p.parse_args();data,excluded,pins=prepare(a.second,a.mixed,a.prior)
    a.output.mkdir(parents=True,exist_ok=False)
    for name,value in (("excluded",excluded),("teacher",data["teacher"]),("held",data["held"]),("pins",pins)):
        _write(a.output/(name+".json"),value)
    print(json.dumps(pins,indent=2))


if __name__=="__main__":main()
