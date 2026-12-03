"""Bounded local reproductive requests, without task inputs or central competence ranking.

This opt-in experiment scheduler enumerates local requests from persisted experience.
It does not run inference, admit candidates, change heads, or apply selection.
"""
import random
from pathlib import Path
from .abi import ContractError
from .environment import identifier
from .qwen3_fragments import _hash
from .social_learning import SocialPopulation
from .social_selection import _source
from .blind_fragment import BlindFragmentCore,observe,spawn_variant
from .coalition_consolidation import request_group,stage_consolidation
from .experience_boundary import experience_boundary

CONTRACT="local-reproductive-requests-v1"
CONTRACT_V2="local-reproductive-requests-v2"
CONTRACT_V3="local-reproductive-requests-v3"
GRAPH_MODE="full-graph-mutation"
Q8_MODE="full-q8-mutation"
MODES=("mutation","recombination","consolidation")
MAX_BIRTHS=3
POPULATION_LIMIT=32

def _seed(*parts):
    return int(_hash(list(parts))[:16],16)%2**63

def _compatible(a,b):
    return (a.id!=b.id and a.pool is b.pool and a.output_width==b.output_width
            and a.feature_mode==b.feature_mode
            and any(not set(range(*x))&set(range(*y)) for x in a.m["plan"] for y in b.m["plan"]))

def _mutable(core):
    # The unchanged spawn rule can choose any existing span; require that
    # every such choice leaves at least one disjoint native layer available.
    layers=core.pool.store.config.num_hidden_layers
    return all(b-a<layers for a,b in core.m["plan"])

def _request(source,boundary,mode,owner,parents,proofs,seed,*,contract=CONTRACT,**extra):
    r={"mode":mode,"requester":owner,"parents":[{"owner":p.id,"artifact_sha256":p.artifact_sha256} for p in parents],
       "proofs":[_hash(p) for p in proofs],"seed":seed,**extra}
    r["id"]="g-"+_hash([contract,source,boundary,r])[:40]
    return r

def plan_generation(pop,session,*,after_episode,oracle_id,seed,max_births=MAX_BIRTHS,full_q8=False,full_graph=False):
    """Enumerate local requests; bounded neutral lotteries, not a cognitive router.

    No task, holdout, external score, or preferred parent is accepted.
    """
    if (not isinstance(pop,SocialPopulation) or pop.experimental_policy!="blind-fragment-v1"
        or pop.db.in_transaction or type(seed) is not int or not 0<=seed<2**63
        or type(max_births) is not int or not 1<=max_births<=MAX_BIRTHS or type(full_q8) is not bool or type(full_graph) is not bool):
        raise ContractError("reproductive request contract")
    for x in (session,oracle_id,after_episode):identifier(x)
    source=_source(pop,session)
    _,boundary=experience_boundary(pop._cooperation,session,after_episode,scope="reproductive request")
    resident={k:v for k,v in sorted(pop.cores.items()) if k not in (source["residency"] or {}).get("archived",[])}
    blind={k:v for k,v in resident.items() if isinstance(v,BlindFragmentCore) and not getattr(v,'full_materialized',False) and not getattr(v.pool,'q8_experimental',False)}
    observations={k:observe(pop._cooperation,session,k,v.artifact_sha256,after_episode=after_episode)
                  for k,v in blind.items()}
    experienced={k:v for k,v in blind.items() if observations[k] is not None}
    requests=[]
    for owner,core in blind.items():
        obs=observations[owner]
        if obs is not None:
            if _mutable(core):
                requests.append(_request(source,boundary,"mutation",owner,[core],[obs],
                                          _seed(seed,owner,"mutation")))
            peers=[k for k,v in experienced.items() if _compatible(core,v)]
            if peers:
                peer=random.Random(_seed(seed,owner,"peer")).choice(peers)
                # Pair is canonical, so both local nominations of the same
                # pair are deduplicated below without a competence score.
                ids=sorted((owner,peer));parents=[experienced[k] for k in ids]
                requests.append(_request(source,boundary,"recombination",owner,parents,
                                          [observations[k] for k in ids],_seed(seed,ids,"recombination")))
        group=request_group(pop._cooperation,session,owner,oracle_id=oracle_id,
                            seed=_seed(seed,owner,"group"),after_episode=after_episode)
        if group is not None and all(p["owner"] in resident and
               resident[p["owner"]].artifact_sha256==p["artifact_sha256"] for p in group["parents"]):
            # One fixed local native plan, no calibration fishing.
            requests.append(_request(source,boundary,"consolidation",owner,
                [resident[p["owner"]] for p in group["parents"]],[group],_seed(seed,owner,"consolidation"),
                plan=core.m["plan"],feature_mode="segment-mean-last-v1"))
    q8_eligible=[];q8_experienced=[]
    if full_q8:
        from .q8_reproduction import eligible_q8_parents
        q8_eligible=eligible_q8_parents(pop,session)
        for owner in q8_eligible:
            core=pop.cores[owner]
            proof=observe(pop._cooperation,session,owner,core.artifact_sha256,after_episode=after_episode)
            if proof is not None:
                q8_experienced.append(owner)
                requests.append(_request(source,boundary,Q8_MODE,owner,[core],[proof],
                    _seed(seed,owner,Q8_MODE),contract=CONTRACT_V2))
    graph_eligible=[];graph_experienced=[]
    if full_graph:
        from .graph_native_core import GraphNativeCore
        from .graph_full_reproduction import observe_graph
        graph_eligible=[k for k,v in resident.items() if type(v) is GraphNativeCore and str(v.device)=='cpu']
        for owner in graph_eligible:
            core=resident[owner]
            proof=observe_graph(pop._cooperation,session,core,after_episode=after_episode)
            if proof is not None:
                graph_experienced.append(owner)
                requests.append(_request(source,boundary,GRAPH_MODE,owner,[core],[proof],
                    _seed(seed,owner,GRAPH_MODE),contract=CONTRACT_V3))
    # Consolidation deduplication retains distinct local source plans.
    unique={}
    for r in sorted(requests,key=lambda r:r["id"]):
        key=(r["mode"],tuple(p["owner"] for p in r["parents"]),
             tuple(r["proofs"]) if r["mode"]=="consolidation" else (),
             _hash(r.get("plan")))
        unique.setdefault(key,r)
    requests=sorted(unique.values(),key=lambda r:r["id"])
    modes=(*MODES,*((Q8_MODE,) if full_q8 else ()),*((GRAPH_MODE,) if full_graph else ()))
    by_mode={m:[r for r in requests if r["mode"]==m] for m in modes}
    available=[m for m in modes if by_mode[m]]
    capacity=min(max_births,max(0,POPULATION_LIMIT-len(pop.cores)))
    rng=random.Random(_seed(seed,source,boundary,"lottery"))
    chosen_modes=rng.sample(available,min(capacity,len(available)))
    chosen=[rng.choice(by_mode[m])["id"] for m in chosen_modes]
    if _source(pop,session)!=source:raise ContractError("reproductive request source changed")
    return {"contract":CONTRACT_V3 if full_graph else CONTRACT_V2 if full_q8 else CONTRACT,"session":session,"oracle_id":oracle_id,"after":boundary,
            "seed":seed,"max_births":max_births,"source":source,
            "resident_blind":list(blind),"experienced":list(experienced),
            "requests":requests,"chosen":chosen,
            **({"q8_eligible":q8_eligible,"q8_experienced":q8_experienced} if full_q8 else {}),
            **({"full_q8":full_q8,"graph_eligible":graph_eligible,"graph_experienced":graph_experienced} if full_graph else {})}

def stage_request(pop,plan,request_id,output):
    """Stage exactly one chosen immutable candidate; never extend population.

    Recompute the full plan from the same source; forged/stale requests fail
    before writing files. Strict consolidation calibration is unchanged.
    """
    if not isinstance(plan,dict) or plan.get("contract") not in (CONTRACT,CONTRACT_V2,CONTRACT_V3):
        raise ContractError("reproductive request plan")
    try:
        actual=plan_generation(pop,plan["session"],after_episode=plan["after"]["episode"],
            oracle_id=plan["oracle_id"],seed=plan["seed"],max_births=plan["max_births"],full_q8=plan["contract"]==CONTRACT_V2 or (plan["contract"]==CONTRACT_V3 and plan["full_q8"]),
            full_graph=plan["contract"]==CONTRACT_V3)
    except (KeyError,TypeError,ValueError) as e:
        raise ContractError("reproductive request plan") from e
    if actual!=plan or request_id not in actual["chosen"]:
        raise ContractError("reproductive request stale or not chosen")
    r=next(v for v in actual["requests"] if v["id"]==request_id)
    if request_id in pop.cores:raise ContractError("reproductive request existing identity")
    output=Path(output);session=actual["session"];boundary=actual["after"]["episode"]
    coop=pop._cooperation;parents=[pop.cores[p["owner"]] for p in r["parents"]]
    if r["mode"]=="consolidation":
        owner=r["requester"];core=pop.cores[owner]
        proof=request_group(coop,session,owner,oracle_id=actual["oracle_id"],
                            seed=_seed(actual["seed"],owner,"group"),after_episode=boundary)
        if proof is None or [_hash(proof)]!=r["proofs"]:raise ContractError("reproductive request proof changed")
        result=stage_consolidation(coop,core.pool,proof,output,id=request_id,plan=r["plan"],
                                   seed=r["seed"],feature_mode=r["feature_mode"])
    elif r["mode"]==Q8_MODE:
        from .q8_reproduction import stage_q8_expert
        parent=parents[0]
        proof=observe(coop,session,parent.id,parent.artifact_sha256,after_episode=boundary)
        if proof is None or [_hash(proof)]!=r["proofs"]:raise ContractError("Q8 reproductive request proof changed")
        manifest=stage_q8_expert(pop,session,output,id=request_id,seed=r["seed"],parent_id=parent.id,experience=proof)
        if manifest is None:raise ContractError("Q8 reproductive request eligibility disappeared")
        result={"status":"STAGED_EXPERIMENTAL","manifest":manifest}
    elif r["mode"]==GRAPH_MODE:
        from .graph_full_reproduction import stage_graph_expert,observe_graph
        parent=parents[0]
        proof=observe_graph(coop,session,parent,after_episode=boundary)
        if proof is None or [_hash(proof)]!=r["proofs"]:raise ContractError("graph reproductive request proof changed")
        pin=stage_graph_expert(pop,session,output,parent_id=parent.id,id=request_id,seed=r["seed"],experience=proof)
        import json
        result={"status":"STAGED_EXPERIMENTAL","manifest":json.loads((output/"manifest.json").read_text(encoding="utf-8"))["manifest"],"material_sha256":pin}
    else:
        for parent,expected in zip(parents,r["proofs"]):
            proof=observe(coop,session,parent.id,parent.artifact_sha256,after_episode=boundary)
            if proof is None or _hash(proof)!=expected:raise ContractError("reproductive request proof changed")
        manifest=spawn_variant(coop,session,parents,output,id=request_id,seed=r["seed"],after_episode=boundary)
        if manifest is None:raise ContractError("reproductive request experience disappeared")
        result={"status":"STAGED_EXPERIMENTAL","manifest":manifest}
    if _source(pop,session)!=actual["source"]:raise ContractError("reproductive staging source changed")
    return {"request":r,**result}
