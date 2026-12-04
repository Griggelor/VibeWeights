"""Independent public development evaluator for the DIRECT operator.

New fixed seeds, disjoint structural signatures from both earlier protocols.
No generated labels or task rows passed to the weight compiler.
"""
from collections import Counter
import random
from .fixture_memo import memoized_fixture
from .abi import ContractError
from .qwen3_fragments import _hash
from .reachability_protocol import (generate as v1_generate,decode,encode,structural_signature,
    bfs_oracle,closure_oracle,bfs_distances,cyclic)
from .reachability_counterfactual import generate as v2_generate,_draw,degrees,edge_swap

CONTRACT="r1-direct-reference-evaluation-v1"
SEEDS=(143001,143002,143003)
SPLITS=("holdout","length_ood","structure_ood")
PAIRS_PER_SEED_SPLIT=24

@memoized_fixture
def generate():
    prior={r["structure"] for data in (v1_generate(),v2_generate()) for r in data["rows"]}
    seen=set(prior);rows=[]
    for seed in SEEDS:
        for split in SPLITS:
            rng=random.Random(int(_hash([CONTRACT,seed,split])[:16],16));accepted=0
            for _ in range(20000):
                if accepted==PAIRS_PER_SEED_SPLIT:break
                pair=_draw(rng,split)
                if pair is None:continue
                sig=[structural_signature(*decode(p)[:2]) for p,_ in pair]
                if len(set(sig))!=2 or set(sig)&seen:continue
                seen.update(sig);key=_hash(sorted(_hash(p) for p,_ in pair))
                for (p,y),s in zip(pair,sig):
                    n,e,_,_=decode(p)
                    rows.append({"seed":seed,"split":split,"pair_id":key,"graph_id":_hash([n,e]),
                        "structure":s,"payload":list(p),"case":_hash(p),"expected":y})
                accepted+=1
            if accepted!=PAIRS_PER_SEED_SPLIT:raise ContractError("DIRECT evaluator generation exhausted")
    return {"contract":CONTRACT,"seeds":list(SEEDS),"splits":list(SPLITS),"rows":rows}

def audit(data):
    if (data.get("contract")!=CONTRACT or data.get("seeds")!=list(SEEDS) or data.get("splits")!=list(SPLITS)
        or type(data.get("rows")) is not list or len(data["rows"])!=2*len(SEEDS)*len(SPLITS)*PAIRS_PER_SEED_SPLIT):
        raise ContractError("DIRECT evaluation dataset")
    prior={r["structure"] for d in (v1_generate(),v2_generate()) for r in d["rows"]}
    seen=set(prior);cases=set();groups={};counts=Counter()
    for r in data["rows"]:
        if set(r)!={"seed","split","pair_id","graph_id","structure","payload","case","expected"} or r["seed"] not in SEEDS or r["split"] not in SPLITS:
            raise ContractError("DIRECT evaluation row")
        p=r["payload"];n,e,s,t=decode(p);sig=structural_signature(n,e);case=_hash(p);y=r["expected"];sp=r["split"]
        if (type(y) is not int or y not in (0,1) or bfs_oracle(p)!=y or closure_oracle(p)!=y
            or sig in seen or sig!=r["structure"] or case in cases or case!=r["case"] or r["graph_id"]!=_hash([n,e])
            or not (10<=n<=12 if sp=="length_ood" else 8<=n<=9) or cyclic(n,e)!=(sp=="structure_ood") or (s,t) in e
            or (y and bfs_distances(n,e,s)[t]<(3 if sp=="length_ood" else 2))):
            raise ContractError("DIRECT evaluation graph/oracle")
        seen.add(sig);cases.add(case);groups.setdefault(r["pair_id"],[]).append(r)
        counts[(r["seed"],sp,y)]+=1
    for key,pair in groups.items():
        if len(pair)!=2:raise ContractError("DIRECT evaluation pair size")
        a,b=pair;na,ea,sa,ta=decode(a["payload"]);nb,eb,sb,tb=decode(b["payload"])
        if (key!=_hash(sorted([a["case"],b["case"]])) or (a["seed"],a["split"])!=(b["seed"],b["split"])
            or {a["expected"],b["expected"]}!={0,1} or (na,sa,ta)!=(nb,sb,tb)
            or degrees(na,ea)!=degrees(nb,eb) or not edge_swap(ea,eb)):
            raise ContractError("DIRECT evaluation pair identity")
    if any(counts[(seed,sp,y)]!=PAIRS_PER_SEED_SPLIT for seed in SEEDS for sp in SPLITS for y in (0,1)):
        raise ContractError("DIRECT evaluation balance")
    return {"dataset_sha256":_hash(data),"pairs":len(groups),"cases":len(cases),
            "excluded_prior_structures":len(prior),"oracle_agreement":len(cases),
            "scope":"fresh fixed public development fixtures, not a private final holdout"}
