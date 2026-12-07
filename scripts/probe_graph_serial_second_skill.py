"""dev213 preregister a genuinely different graph-label hypothesis.

Teacher and held cohorts are disjoint from all prior structural signatures.
Each size/structure stratum balances parity × majority × query reachability,
so neither existing binary answer (nor their combination) determines the
new target in that stratum. No neural competence claim or training here.
"""
import argparse,json,random
from collections import Counter
from pathlib import Path
from vibeweights.qwen3_fragments import _hash,_write
from vibeweights.reachability_protocol import decode,encode,bfs_distances,bfs_oracle,closure_oracle,cyclic,structural_signature
from vibeweights.majority_curriculum import label,audit_rows
from vibeweights.serial_second_skill import teacher,checker,CONTRACT,TAG
from probe_graph_serial_persistent_plasticity import read_plan
from probe_graph_serial_persistent_revision import load
from probe_graph_serial_selection_readback import require

LAYOUT={"teacher":((8,False),(9,False),(10,False)),
        "held":((11,False),(12,False),(9,True))}
INGRESS_LAYOUT=(("holdout",8,4),("holdout",11,4))
INGRESS="3d3bf04ce00ade2e053359e0b13c7b07db0705cb6eb4bf161d5e86003dbb704d"
FRESH="1ceefa9a1cba9eba1f7ae7d98415b2cb3699e604a3df743f32dc02307f913b6d"
QUOTA=2
MAX_TRIES=40000


def exclusion(prior,fresh,ingress):
    data,pins=read_plan(fresh,prior)
    require(pins["data_sha256"]==FRESH,"second skill exact dev210 cohort")
    seen=set(load(fresh,"excluded.json"))
    seen.update(r["structure"] for rows in data.values() for r in rows if r["structure"] is not None)
    require(len(seen)==8394,"second skill prior exact exclusion")
    report=load(ingress,"report.json");raw=load(ingress,"fixtures.json")
    require(report["ingress_pass"] and len(report["gates"])==17 and all(report["gates"].values())
            and report["plan_sha256"]==INGRESS==_hash(report["plan"])
            and report["fixture_sha256"]==_hash(raw),"second skill exact dev211 evidence")
    audit_rows(raw,seen,INGRESS_LAYOUT)
    seen.update(r["structure"] for r in raw)
    require(len(seen)==8410,"second skill complete prior exclusion")
    return seen


def generate(seen,phase):
    rows=[]
    for n,loop in LAYOUT[phase]:
        rng=random.Random(int(_hash(["dev213-second-skill",phase,n,loop])[:16],16))
        counts=Counter()
        for attempt in range(MAX_TRIES):
            if sum(counts.values())==8*QUOTA:break
            order=list(range(n));rng.shuffle(order)
            density=rng.choice((.12,.18,.24,.30,.36,.42))
            possible=[(u,v) for u in order for v in order if u!=v] if loop else [(u,v) for i,u in enumerate(order) for v in order[i+1:]]
            edges=tuple(sorted(e for e in possible if rng.random()<density))
            if not 2<=len(edges)<=61 or cyclic(n,edges)!=loop:continue
            options=[]
            for s in order:
                reached=bfs_distances(n,edges,s);count=len(reached)
                parity=int(count%2==0);majority=int(2*count>n)
                for t in order:
                    if s==t or (s,t) in edges:continue
                    reach=int(t in reached)
                    k=(parity,majority,reach)
                    if counts[k]<QUOTA:options.append((s,t,k,count))
            if not options:continue
            sig=structural_signature(n,edges)
            if sig in seen:continue
            # Fixed seeded choice among least-filled strata, no model feedback.
            minimum=min(counts[k] for _,_,k,_ in options)
            s,t,k,count=rng.choice([x for x in options if counts[x[2]]==minimum])
            p=[TAG,*encode(n,edges,s,t)]
            y=teacher(p)
            require(y==k[0] and checker(p,y) and not checker(p,1-y),"second skill independent label")
            rows.append({"payload":p,"expected":y,"size":n,"cyclic":loop,"structure":sig,
                         "majority":k[1],"reachability":k[2],"reachable_count":count})
            seen.add(sig);counts[k]+=1
        require(counts==Counter({(p,m,r):QUOTA for p in (0,1) for m in (0,1) for r in (0,1)}),
                f"second skill balanced stratum exhaustion {phase}/{n}/{loop}")
    random.Random(213101 if phase=="teacher" else 213102).shuffle(rows)
    return rows


def audit(data,excluded):
    require(set(data)==set(LAYOUT) and len(excluded)==8410,"second skill exact partitions")
    seen=set(excluded)
    for phase,strata in LAYOUT.items():
        counts=Counter()
        for r in data[phase]:
            require(set(r)=={"payload","expected","size","cyclic","structure","majority","reachability","reachable_count"},
                    "second skill fixture schema")
            p=r["payload"];n,e,s,t=decode(p[1:]);sig=structural_signature(n,e)
            m,count=label(p[1:]);reach=bfs_oracle(p[1:]);y=teacher(p)
            require(p[0]==TAG and len(p)<=128 and (s,t) not in e and n==r["size"] and cyclic(n,e)==r["cyclic"]
                    and sig==r["structure"] and sig not in seen and y==r["expected"] and checker(p,y)
                    and not checker(p,1-y) and m==r["majority"] and count==r["reachable_count"]
                    and reach==r["reachability"]==closure_oracle(p[1:]),"second skill independently checked row")
            seen.add(sig);counts[n,r["cyclic"],y,m,reach]+=1
        wanted=Counter({(n,loop,p,m,r):QUOTA for n,loop in strata for p in (0,1) for m in (0,1) for r in (0,1)})
        require(counts==wanted and len(data[phase])==48,"second skill balanced old-answer combinations")
    require(len(seen)==8506,"second skill 96 novel structural signatures")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("prior","fresh","ingress","output"):p.add_argument("--"+n,type=Path,required=True)
    a=p.parse_args();excluded=exclusion(a.prior,a.fresh,a.ingress);seen=set(excluded)
    data={phase:generate(seen,phase) for phase in ("teacher","held")}
    audit(data,excluded)
    pins={"contract":CONTRACT,"status":"PREPARED","excluded_structures":8410,"new_structures":96,
          "excluded_sha256":_hash(sorted(excluded)),"teacher_sha256":_hash(data["teacher"]),
          "held_sha256":_hash(data["held"]),"data_sha256":_hash(data),"teacher_cases":48,"held_cases":48,
          "old_answer_combinations_balanced":True,"native_episodes":0,"learning_authorized":False}
    a.output.mkdir(parents=True,exist_ok=False)
    for name,value in (("excluded",sorted(excluded)),("teacher",data["teacher"]),("held",data["held"]),("pins",pins)):
        _write(a.output/(name+".json"),value)
    print(json.dumps(pins,indent=2))

if __name__=="__main__":main()
