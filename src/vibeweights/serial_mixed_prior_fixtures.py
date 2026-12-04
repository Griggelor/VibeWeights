"""Fresh, independent second-competence teacher and retention tests.

Only fixture construction and independent evaluation use the target
supermajority predicate. Inference never imports this experiment.
"""
from collections import Counter,defaultdict
import random

from .abi import ContractError
from .qwen3_fragments import _hash
from .reachability_protocol import decode,bfs_distances,bfs_oracle,closure_oracle,cyclic,structural_signature
from .reachability_counterfactual import _draw,degrees,edge_swap
from .majority_curriculum import label,draw_rows,audit_rows
RETENTION_PLAN=(("holdout",8,8),("holdout",10,8),("holdout",11,8),("size_ood",9,12),("size_ood",12,12),("structure_ood",8,12),("structure_ood",9,12))

SEEDS_DATA=(165101,165102)
PRIOR=4034
PLAN=(("practice",8,8),("practice",9,8),("practice",10,8),
      ("holdout",8,8),("holdout",9,8),("holdout",10,8),
      ("size_ood",11,12),("size_ood",12,12),
      ("structure_ood",8,12),("structure_ood",9,12))
HELD_PLAN=tuple(p for p in PLAN if p[0]!="practice")


def require(ok,why):
    if not ok:raise ContractError(why)


def boundary(n):
    k=(2*n+2)//3
    return {k-1,k}


def second_label(payload):
    n,*_=decode(payload)
    majority,k=label(payload)
    return int(3*k>=2*n),majority,k


def draw_second(excluded,*,seed,plan=PLAN,max_payload=None):
    require(max_payload is None or type(max_payload) is int and 4<=max_payload<=128,"second transport cap")
    seen=set(excluded);rows=[]
    for split,size,goal in plan:
        rng=random.Random(int(_hash(["second",seed,split,size])[:16],16))
        family="structure_ood" if split=="structure_ood" else "length_ood" if size>=10 else "holdout"
        made=0
        for _ in range(60000):
            if made==goal:break
            pair=_draw(rng,family)
            if pair is None or pair[0][0][0]!=size or (max_payload is not None and any(len(p)>max_payload for p,_ in pair)):continue
            if {len(bfs_distances(*decode(p)[:3])) for p,_ in pair}!=boundary(size):continue
            sigs=[structural_signature(*decode(p)[:2]) for p,_ in pair]
            if len(set(sigs))!=2 or set(sigs)&seen:continue
            pair_id=_hash(sorted(_hash(p) for p,_ in pair))
            for (p,reach),sig in zip(pair,sigs):
                y,old,k=second_label(p)
                rows.append({"split":split,"size":size,"structure":sig,"pair_id":pair_id,
                    "payload":list(p),"expected":y,"majority":old,"reachability":reach,"reachable_count":k})
            seen.update(sigs);made+=1
        require(made==goal,f"second fixture exhaustion {split}/{size}")
    audit_second(rows,excluded,plan)
    return rows


def audit_second(rows,excluded,plan=PLAN):
    seen=set(excluded);groups=defaultdict(list);counts=Counter()
    for r in rows:
        require(set(r)=={"split","size","structure","pair_id","payload","expected","majority",
            "reachability","reachable_count"},"second row schema")
        p=r["payload"];n,e,s,t=decode(p);sig=structural_signature(n,e);y,old,k=second_label(p)
        require(r["size"]==n and r["structure"]==sig and sig not in seen and
            (r["expected"],r["majority"],r["reachable_count"])==(y,old,k) and
            r["reachability"]==bfs_oracle(p)==closure_oracle(p) and
            cyclic(n,e)==(r["split"]=="structure_ood") and (s,t) not in e,"second independent oracle/structure")
        seen.add(sig);groups[r["pair_id"]].append(r);counts[(r["split"],n,y)]+=1
    for key,pair in groups.items():
        require(len(pair)==2,"second pair count")
        a,b=pair;na,ea,sa,ta=decode(a["payload"]);nb,eb,sb,tb=decode(b["payload"])
        require((na,sa,ta)==(nb,sb,tb) and a["split"]==b["split"] and
            {a["expected"],b["expected"]}=={0,1} and {a["reachability"],b["reachability"]}=={0,1} and
            {a["reachable_count"],b["reachable_count"]}==boundary(na) and degrees(na,ea)==degrees(nb,eb)
            and edge_swap(ea,eb) and key==_hash(sorted(_hash(r["payload"]) for r in pair)),"second matched pair")
    require(counts==Counter({(s,n,y):g for s,n,g in plan for y in (0,1)}),"second allocation")


def histories(excluded):
    seen=set(excluded);require(len(seen)==PRIOR,"continual exclusion count")
    result={}
    for seed in SEEDS_DATA:
        rows=draw_second(seen,seed=seed);seen.update(r["structure"] for r in rows)
        old=draw_rows(seen,RETENTION_PLAN,seed=seed);audit_rows(old,seen,RETENTION_PLAN)
        seen.update(r["structure"] for r in old)
        tr=[r for r in rows if r["split"]=="practice"];held=[r for r in rows if r["split"]!="practice"]
        require(len(tr)==48 and len(held)==len(old)==144,"continual history cardinality")
        result[str(seed)]={"teacher":tr,"held":held,"retention":old}
    require(len(seen)==PRIOR+672,"continual disjoint histories")
    return result
