"""R1 v2 public development protocol: degree-preserving edge-swap pairs.

Same n, source, target, every node's in/out degree and edge count, opposite
reachability. Both graph members remain in one split. No solution traces
are exposed as model input. The original v1 fixtures are preserved.
"""
from collections import Counter
from itertools import combinations
import random
from .fixture_memo import memoized_fixture
from .abi import ContractError
from .qwen3_fragments import _hash
from .reachability_protocol import (generate as v1_generate,encode,decode,bfs_distances,
    bfs_oracle,closure_oracle,cyclic,structural_signature,SPLITS,MAX_EDGES)
from .reachability_baselines import statistics

CONTRACT="r1-degree-matched-counterfactual-v1"
SEEDS=(141001,141002,141003)
MAX_ATTEMPTS=20000

def degrees(n,edges):
    inc=[0]*n;out=[0]*n
    for u,v in edges:out[u]+=1;inc[v]+=1
    return tuple(inc),tuple(out)

def edge_swap(a,b):
    removed=set(a)-set(b);added=set(b)-set(a)
    if len(removed)!=2 or len(added)!=2:return False
    (u,v),(x,y)=sorted(removed)
    return u!=x and v!=y and added=={(u,y),(x,v)}

def _draw(rng,split):
    n=rng.randrange(10,13) if split=="length_ood" else rng.randrange(8,10)
    order=list(range(n));rng.shuffle(order);p=rng.choice((.20,.30,.40))
    loop=split=="structure_ood"
    possible=[(u,v) for u in order for v in order if u!=v] if loop else [(u,v) for i,u in enumerate(order) for v in order[i+1:]]
    e=tuple(sorted((u,v) for u,v in possible if rng.random()<p))
    if len(e)<2 or len(e)>MAX_EDGES or cyclic(n,e)!=loop:return None
    original=set(e);swaps=list(combinations(e,2));rng.shuffle(swaps)
    old=[bfs_distances(n,e,s) for s in range(n)]
    minimum=3 if split=="length_ood" else 2
    for (u,v),(x,y) in swaps[:96]:
        added={(u,y),(x,v)}
        if u==x or v==y or u==y or x==v or added&original:continue
        other=tuple(sorted((original-{(u,v),(x,y)})|added))
        if cyclic(n,other)!=loop:continue
        queries=[]
        for s in range(n):
            new=bfs_distances(n,other,s)
            for t in range(n):
                if s==t or (s,t) in original or (s,t) in added:continue
                if old[s].get(t,0)>=minimum and t not in new:queries.append((s,t,1))
                elif new.get(t,0)>=minimum and t not in old[s]:queries.append((s,t,0))
        if queries:
            s,t,label=rng.choice(queries)
            pair=[(encode(n,e,s,t),label),(encode(n,other,s,t),1-label)]
            rng.shuffle(pair)
            return pair
    return None

@memoized_fixture
def generate():
    prior={r["structure"] for r in v1_generate()["rows"]}
    seen=set(prior);rows=[]
    for seed in SEEDS:
        for split,count in SPLITS.items():
            rng=random.Random(int(_hash([CONTRACT,seed,split])[:16],16));accepted=0
            for _ in range(MAX_ATTEMPTS):
                if accepted==count:break
                pair=_draw(rng,split)
                if pair is None:continue
                signatures=[structural_signature(*decode(p)[:2]) for p,_ in pair]
                if len(set(signatures))!=2 or set(signatures)&seen:continue
                seen.update(signatures)
                pair_id=_hash(sorted(_hash(p) for p,_ in pair))
                for (p,label),sig in zip(pair,signatures):
                    n,e,s,t=decode(p)
                    rows.append({"seed":seed,"split":split,"pair_id":pair_id,"graph_id":_hash([n,e]),
                        "structure":sig,"payload":list(p),"case":_hash(p),"expected":label})
                accepted+=1
            if accepted!=count:raise ContractError("counterfactual generation exhausted")
    return {"contract":CONTRACT,"seeds":list(SEEDS),"splits":SPLITS.copy(),"rows":rows}

def audit(data):
    if (data.get("contract")!=CONTRACT or data.get("seeds")!=list(SEEDS) or data.get("splits")!=SPLITS
        or type(data.get("rows")) is not list or len(data["rows"])!=2*len(SEEDS)*sum(SPLITS.values())):
        raise ContractError("counterfactual dataset contract")
    prior={r["structure"] for r in v1_generate()["rows"]}
    seen=set(prior);cases=set();groups={};counts=Counter()
    for r in data["rows"]:
        if set(r)!={"seed","split","pair_id","graph_id","structure","payload","case","expected"} or r["seed"] not in SEEDS or r["split"] not in SPLITS:
            raise ContractError("counterfactual row contract")
        p=r["payload"];n,e,s,t=decode(p);label=r["expected"];split=r["split"]
        sig=structural_signature(n,e);case=_hash(p)
        if (type(label) is not int or label not in (0,1) or bfs_oracle(p)!=label or closure_oracle(p)!=label
            or r["structure"]!=sig or sig in seen or r["case"]!=case or case in cases or r["graph_id"]!=_hash([n,e])
            or not (10<=n<=12 if split=="length_ood" else 8<=n<=9)
            or cyclic(n,e)!=(split=="structure_ood") or (s,t) in e):
            raise ContractError("counterfactual graph/oracle/split identity")
        if label and bfs_distances(n,e,s)[t]<(3 if split=="length_ood" else 2):
            raise ContractError("counterfactual positive path length")
        seen.add(sig);cases.add(case);groups.setdefault(r["pair_id"],[]).append(r)
        counts[(r["seed"],split,label)]+=1
    for key,pair in groups.items():
        if len(pair)!=2:raise ContractError("counterfactual pair size")
        a,b=pair;na,ea,sa,ta=decode(a["payload"]);nb,eb,sb,tb=decode(b["payload"])
        if (key!=_hash(sorted([a["case"],b["case"]])) or (a["seed"],a["split"])!=(b["seed"],b["split"])
            or {a["expected"],b["expected"]}!={0,1} or (na,sa,ta)!=(nb,sb,tb)
            or degrees(na,ea)!=degrees(nb,eb) or not edge_swap(ea,eb)
            or not statistics(a["payload"]).equal(statistics(b["payload"]))):
            raise ContractError("counterfactual matched local statistics")
    for seed in SEEDS:
        for split,count in SPLITS.items():
            if any(counts[(seed,split,y)]!=count for y in (0,1)):raise ContractError("counterfactual balance")
    return {"status":"PROTOCOL_PASS","dataset_sha256":_hash(data),"pairs":len(groups),"graphs":len(cases),
        "cases":len(cases),"prior_excluded_structures":len(prior),"degree_matched_pairs":len(groups),
        "oracle_agreement":len(cases),"local_statistics_identical_pairs":len(groups),
        "splits":{k:{"pairs":v*len(SEEDS),"cases":2*v*len(SEEDS),
                     "any_deterministic_local_statistics_correct":v*len(SEEDS),
                     "any_deterministic_local_statistics_both_correct":0} for k,v in SPLITS.items()},
        "scope":"public counterfactual pairs; no guarantee against all shortcuts or independent private final test"}
