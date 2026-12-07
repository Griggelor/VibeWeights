"""Frozen interface diagnosis using actual local peer operations.

No population episode, historical rewrite, teacher input or training.
"""
import math
from .qwen3_fragments import _hash
from .serial_perception_migration import encode
from .serial_persistent_runtime import _head_pin
from .social_serial import require,subsets,METRICS,ZERO
from .social_serial_context import limits
from .serial_workspace import SerialWorkspace
from .social_serial_consent import verify_decisions

CONTRACT="serial-frozen-shortest-interface-baseline-v1"

def activation(heads,owners,z):
    return {o:math.fsum(a*b for a,b in zip(heads[o,""][0],z)) for o in owners}

def inspect_groups(peers,heads,registry,payload,*,episode,grant,budget):
    """No label/teacher/oracle supplied to this function."""
    owners={o:p.artifact_sha256 for o,p in sorted(peers.items())}
    require(len(owners)==6 and owners==grant["owners"] and len(heads)==36
            and set(heads)=={(o,p) for o in owners for p in ["",*sorted(set(owners)-{o})]},
            "frozen diagnostic exact six-owner interface")
    require(grant["contract"]==CONTRACT and grant["schedule"].get(episode)==_hash(payload)
            and grant["encoder_sha256"]==_hash(["numeric-leading-symbol-registry-v1",registry])
            and grant["heads_sha256"]==_head_pin(heads) and grant["budget"]==budget
            and grant["learning_authorized"] is False and grant["population_episode_authorized"] is False,
            "frozen diagnostic exact external schedule and encoder")
    z=encode(registry,payload);scores=activation(heads,owners,z)
    plans={};total=dict(ZERO)
    for group in subsets(owners,limit=6):
        cap={**ZERO,"subsets":1,"oracle_calls":1}
        for o in group:
            for k,v in peers[o].cost(payload).items():
                require(k in METRICS and type(v) is int and v>=0,"frozen diagnostic local budget")
                cap[k]+=v
        plans[group]=cap
        for k in METRICS:total[k]+=cap[k]
    require(all(total[k]<=budget[k] for k in METRICS),"frozen diagnostic aggregate budget")
    rows=[];actual=dict(ZERO)
    for idx,(group,cap) in enumerate(plans.items()):
        ws=SerialWorkspace(session="dev225-interface-diagnostic",episode=episode,
             attempt=f"{idx}-{_hash([_hash(grant),episode,group])}",population_sha256=grant["population_sha256"],
             payload_sha256=_hash(payload),owners=owners,eligible=group,limits=limits(payload,receivers=3))
        ps=[peers[o] for o in group]
        requests={p.id:p.request(ws,payload) for p in ps}
        offers={p.id:p.publish(ws,payload) for p in ps}
        decisions=[]
        for p in ps:
            local={k:math.fsum(a*b for a,b in zip(heads[p.id,k][0],z)) for k in group if k!=p.id}
            d=p.choose_consent(ws,offers[p.id],local)
            if d is not None:decisions.append(d)
        contributions={};forwards=buffers=0
        for p in ps:
            y,n,b=p.resolve(ws,requests[p.id],payload)
            require(y in (-1.,0.,1.) and type(n) is int and n>=0 and type(b) is int and b>=0,
                    "frozen diagnostic signed contribution")
            contributions[p.id]=y;forwards+=n;buffers+=b
        record=ws.finish()
        require(set(record["grants"])==set(record["consumed"]),"frozen diagnostic grants consumed")
        verify_decisions(decisions,record)
        usage={"subsets":1,"owner_steps":len(group),"native_forwards":forwards,"buffer_bytes":buffers,
               "activation_bytes":record["published_bytes"],"events":len(record["events"]),"oracle_calls":1}
        require(all(usage[k]<=cap[k] for k in METRICS),"frozen diagnostic actual bound")
        for k in METRICS:actual[k]+=usage[k]
        rows.append({"members":list(group),"candidate":math.fsum(contributions.values()),
                     "contributions":contributions,"usage":usage,"workspace":record,
                     "workspace_sha256":_hash(record),"consent":decisions})
    require(len(rows)==64 and actual["owner_steps"]==192,"frozen diagnostic complete intervention coverage")
    return {"episode":episode,"payload_sha256":_hash(payload),"impulse":z,"scores":scores,
            "self_activated":[o for o in owners if scores[o]>.35],
            "planned":total,"actual":actual,"attempts":rows}

def assess(result,oracle):
    """External verifier sees outputs only after all subsets ran."""
    for row in result["attempts"]:
        y=row["candidate"];ok,u=oracle((y,))
        require(type(ok) is bool and type(u) in (float,int) and math.isfinite(u),"frozen diagnostic oracle")
        row["verified"]=bool(ok and y in (-1.,1.))
        row["utility"]=float(u)
    return result

def classify(results):
    require(bool(results),"frozen diagnostic nonempty evidence")
    forwards=sum(r["actual"]["native_forwards"] for r in results)
    nonzero=sum(a["candidate"]!=0. for r in results for a in r["attempts"])
    correct=sum(a["verified"] for r in results for a in r["attempts"])
    abstentions=sum(a["candidate"]==0. for r in results for a in r["attempts"])
    return {"cases":len(results),"subset_attempts":sum(len(r["attempts"]) for r in results),
            "owner_steps":sum(r["actual"]["owner_steps"] for r in results),
            "native_forwards":forwards,"nonzero_candidates":nonzero,"verified_candidates":correct,
            "abstentions":abstentions,"natural_empty_cases":sum(not r["self_activated"] for r in results),
            "outcome":"NO_EXPOSED_INTERFACE" if forwards==0 and nonzero==0 else "EXPOSED_INTERFACE_MEASURED",
            "intrinsic_weight_deficit_established":False}


def pair_discrimination(cases,results):
    pairs={}
    for case,result in zip(cases,results):
        if case["pair_id"] is not None:pairs.setdefault(case["pair_id"],[]).append((case,result))
    both_correct=0;discriminated=0;attempts=0
    for pair in pairs.values():
        require(len(pair)==2 and {c["expected"] for c,_ in pair}=={0,1},"frozen diagnostic exact opposite pair")
        a,b=(r for _,r in pair)
        require(len(a["attempts"])==len(b["attempts"])==64,"frozen diagnostic exact pair groups")
        for x,y in zip(a["attempts"],b["attempts"]):
            require(x["members"]==y["members"],"frozen diagnostic paired coalition")
            attempts+=1
            discriminated+=int(x["candidate"] in (-1.,1.) and y["candidate"]==-x["candidate"])
            both_correct+=int(x["verified"] and y["verified"])
    return {"pairs":len(pairs),"matched_coalition_comparisons":attempts,
            "opposite_signed_outputs":discriminated,"both_correct":both_correct}
