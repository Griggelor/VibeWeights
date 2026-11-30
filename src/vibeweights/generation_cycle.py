"""Repeatable bounded experimental generation driver.

Host-provided independent learning/oracle schedule; local evidence requests
and optional neutral random exploration, not a central cognitive router.
Separate experimental admission and selection reports; no deletion/archive.
"""
import json
from pathlib import Path
from .abi import ContractError
from .environment import identifier
from .qwen3_fragments import _hash,_write
from .social_learning import SocialPopulation
from .social_selection import _source,evaluate_selection,MIN_FAMILIES,MIN_FAMILY_CASES
from .local_reproduction import plan_generation,stage_request
from .random_weight_exploration import choose_parent,stage_random_exploration
from .full_expert_mutation import choose_full_parent,stage_full_expert,FullExpertCore
from .blind_fragment import BlindFragmentCore
from .experience_boundary import experience_boundary

CONTRACT="bounded-generation-cycle-v1"
MAX_PRACTICE=384
MAX_HISTORY=8192
MAX_BIRTHS=3

def _seed(seed,*parts):return int(_hash([seed,*parts])[:16],16)%2**63

def _history(pop,session):
    rows=pop.db.execute("SELECT episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1 WHERE session=? ORDER BY rowid LIMIT ?",
                       (session,MAX_HISTORY+1)).fetchall()
    if len(rows)>MAX_HISTORY:raise ContractError("generation history budget")
    records=[];seen=set()
    for ep,spec,raw,sha in rows:
        try:
            r=json.loads(raw)
            if (_hash(r)!=sha or r["session"]!=session or r["episode"]!=ep or r["spec_sha256"]!=spec):
                raise ContractError("generation history integrity")
            records.append((ep,sha));seen.add(_hash(r["payload"]))
        except ContractError:raise
        except (ValueError,TypeError,KeyError) as e:raise ContractError("generation history integrity") from e
    return records,seen

def _schedule(pop,session,practice,held):
    if (type(practice) not in (list,tuple) or not 8<=len(practice)<=MAX_PRACTICE
        or type(held) not in (list,tuple) or not 8<=len(held)<=128):
        raise ContractError("generation schedule bounds")
    history,seen=_history(pop,session);episodes={r[0] for r in history};families={};held_hash=set()
    if len(history)+len(practice)>MAX_HISTORY:raise ContractError("generation history budget")
    for row in held:
        if (type(row) is not dict or set(row)!={"family","impulse","payload","oracle","oracle_id","seed"}
            or not callable(row["oracle"]) or type(row["seed"]) is not int or not 0<=row["seed"]<2**63):
            raise ContractError("generation held contract")
        identifier(row["family"]);identifier(row["oracle_id"])
        key=_hash(list(row["payload"]))
        if key in seen or key in held_hash:raise ContractError("generation held overlap")
        held_hash.add(key);families[row["family"]]=families.get(row["family"],0)+1
    if len(families)<MIN_FAMILIES or min(families.values())<MIN_FAMILY_CASES:
        raise ContractError("generation held coverage")
    hashes=[]
    for row in practice:
        if (type(row) is not dict or set(row)!={"episode","impulse","payload","oracle","oracle_id","seed"}
            or not callable(row["oracle"]) or type(row["seed"]) is not int or not 0<=row["seed"]<2**63):
            raise ContractError("generation practice contract")
        identifier(row["episode"]);identifier(row["oracle_id"])
        key=_hash(list(row["payload"]))
        if row["episode"] in episodes or key in seen or key in held_hash:
            raise ContractError("generation practice overlap")
        episodes.add(row["episode"]);seen.add(key);hashes.append(key)
    return history,hashes

def advance_generation(pop,session,*,after_episode,oracle_id,seed,practice,held,output,
                       recall=True,random_exploration=False,max_births=MAX_BIRTHS,random_mode="full",random_rate=.05,
                       proposal_policy="composite-alternatives-v1"):
    """Stage/admit from prior local evidence, then learn and independently assess.

    Returned next_after_episode is the original source tail, so the next round
    can only use observations made after this generation started. A neutral
    random exploration slot is reserved only if enabled and capacity exists.
    No implicit selection transition or archival. On execution failure, earlier
    committed episodes are retained; caller must restore/reconcile, not replay
    an interrupted round with this same output directory.
    """
    if (not isinstance(pop,SocialPopulation) or pop.experimental_policy!="blind-fragment-v1"
        or pop.db.in_transaction or type(seed) is not int or not 0<=seed<2**63
        or type(recall) is not bool or type(random_exploration) is not bool
        or type(max_births) is not int or not 0<=max_births<=MAX_BIRTHS
        or random_mode not in ("full","adapter")
        or type(random_rate) not in (int,float) or random_rate not in (0.,.05)):
        raise ContractError("generation contract")
    for x in (session,after_episode,oracle_id):identifier(x)
    source=_source(pop,session)
    if source["episode_tail"] is None:raise ContractError("generation source tail")
    _,boundary=experience_boundary(pop._cooperation,session,after_episode,scope="generation")
    old,hashes=_schedule(pop,session,practice,held)
    root=Path(output).resolve()
    if root.exists():raise ContractError("generation output already exists")
    capacity=min(max_births,32-len(pop.cores));random_seed=_seed(seed,"random")
    chooser=choose_full_parent if random_mode=="full" else choose_parent
    random_parent=chooser(pop,session,seed=random_seed) if random_exploration and capacity else None
    local_budget=capacity-int(random_parent is not None)
    local=plan_generation(pop,session,after_episode=after_episode,oracle_id=oracle_id,
                          seed=_seed(seed,"local"),max_births=local_budget) if local_budget else None
    root.mkdir(parents=True,exist_ok=False)
    new=[];attempts=[]
    if local is not None:
        for request_id in local["chosen"]:
            path=root/request_id
            result=stage_request(pop,local,request_id,path)
            manifest=result.get("manifest")
            attempts.append({"id":request_id,"mode":result["request"]["mode"],"status":result["status"],
                             "manifest_sha256":None if manifest is None else _hash(manifest),
                             "fit":result.get("report")})
            if manifest is not None:
                request=BlindFragmentCore(pop.cores[result["request"]["requester"]].pool,path,evidence_store=pop._cooperation)
                new.append(request)
    if random_parent is not None:
        child_id="r-"+_hash([CONTRACT,session,source["episode_tail"][0],random_parent,random_seed])[:40]
        if child_id in pop.cores:raise ContractError("generation random identity collision")
        path=root/child_id
        stage=stage_full_expert if random_mode=="full" else stage_random_exploration
        m=stage(pop,session,path,id=child_id,seed=random_seed,rate=random_rate)
        if m is None or m["parents"][0]["owner"]!=random_parent:
            raise ContractError("generation random parent changed")
        new.append(FullExpertCore(path,evidence_store=pop._cooperation) if random_mode=="full" else
                   BlindFragmentCore(pop.cores[random_parent].pool,path,evidence_store=pop._cooperation))
        attempts.append({"id":child_id,"mode":"random_full_weight" if random_mode=="full" else "random_adapter_weight","status":"STAGED_EXPERIMENTAL",
                         "manifest_sha256":_hash(m),"parent":random_parent,"rate":random_rate,"fit":None})
    if _source(pop,session)!=source:raise ContractError("generation staging changed source")
    original_heads=pop.db.execute("SELECT * FROM social_heads_v1 ORDER BY session,owner,peer,revision").fetchall()
    original_ids=dict(pop.identities)
    if new:pop=pop.extend(session,new,expected_sha=source["population_sha256"])
    if (pop.db.execute("SELECT * FROM social_heads_v1 ORDER BY session,owner,peer,revision").fetchall()!=original_heads
        or any(pop.identities[k]!=v for k,v in original_ids.items())):
        raise ContractError("generation changed parent or heads")
    admitted=_source(pop,session)
    rows=[]
    for i,case in enumerate(practice):
        r=pop.run(session,case["episode"],case["impulse"],case["payload"],case["oracle"],
            oracle_id=case["oracle_id"],seed=case["seed"],learn=True,recall=recall,
            proposal_policy=proposal_policy,shots=int(i%2==0),empty_shots=int(i%2!=0),
            shot_recall=True,cold_shots=True,peer_credit_policy="counterfactual-shot-v1")
        if r["historical"]:raise ContractError("generation reused episode")
        rows.append(r)
    final_history,_=_history(pop,session)
    if final_history[:len(old)]!=old or [x[0] for x in final_history[len(old):]]!=[r["episode"] for r in practice]:
        raise ContractError("generation append-only history")
    after=_source(pop,session)
    # Independent verifier, frozen paired include/exclude comparison.
    # Dependency clearance is not inferred by the scheduler.
    selections={c.id:evaluate_selection(pop,session,c.id,held,dependencies_clear=False,
                                        proposal_policy=proposal_policy,recall=recall) for c in new}
    if _source(pop,session)!=after:raise ContractError("generation assessment changed learning state")
    report={"contract":CONTRACT,"status":"COMPLETED","source":source,"boundary":boundary,
        "local_plan":local,"attempts":attempts,"new_ids":[c.id for c in new],
        "admitted":admitted,"source_after":after,"next_after_episode":source["episode_tail"][0],
        "random_mode":random_mode,"random_rate":random_rate,"birth_budget":max_births,"practice_sha256":hashes,"practice":{"cases":len(rows),"passed":sum(r["verified"] for r in rows),
            "core_calls":sum(r["core_calls"] for r in rows),
            "new_evaluations":{c.id:sum(c.id in r.get("evaluated_members",r["members"]) for r in rows) for c in new},
            "new_positive":{c.id:sum(r["verified"] and r["marginal"].get(c.id,0)>0 for r in rows) for c in new}},
        "selection_reports":selections,"residency_applied":False}
    _write(root/"report.json",report)
    return pop,report
