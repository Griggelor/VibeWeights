"""Seven-owner frozen intervention experiment, separate from population policy.

No receipt is appended to the historical population. This is a bounded
external diagnostic, not a production scheduler or natural assimilation.
"""
import math
from .qwen3_fragments import _hash
from .serial_perception_migration import encode
from .serial_persistent_runtime import _head_pin
from .social_serial import require,METRICS,ZERO,normalize_budget
from .social_serial_context import limits
from .serial_workspace import SerialWorkspace
from .social_serial_consent import verify_decisions
from .serial_temporal_peer import groups,full_subset_plan,NEW_OWNER

CONTRACT="serial-seven-frozen-diagnostic-v1"
# Explicit experimental ceilings. Not a production budget increase.
BUDGET={"contract":"serial-causal-logical-budget-v1","subsets":128,"oracle_calls":128,
        "owner_steps":448,"native_forwards":1152,"buffer_bytes":128*1024*1024,
        "activation_bytes":16384,"events":1024}

def inspect_groups(peers,heads,registry,payload,*,episode,grant):
    owners={o:p.artifact_sha256 for o,p in sorted(peers.items())}
    require(len(owners)==7 and NEW_OWNER in owners and owners==grant["owners"]
            and len(heads)==49 and set(heads)=={(o,p) for o in owners for p in ["",*sorted(set(owners)-{o})]},
            "seven exact diagnostic topology")
    budget=normalize_budget(grant["budget"])
    require(grant["contract"]==CONTRACT and budget==BUDGET and grant["schedule"].get(episode)==_hash(payload)
            and grant["encoder_sha256"]==_hash(["numeric-leading-symbol-registry-v1",registry])
            and grant["heads_sha256"]==_head_pin(heads)
            and grant["learning_authorized"] is False and grant["population_episode_authorized"] is False
            and grant["admission_authorized"] is False,"seven exact frozen experimental grant")
    z=encode(registry,payload);scores={o:math.fsum(a*b for a,b in zip(heads[o,""][0],z)) for o in owners}
    total=full_subset_plan(peers,payload)
    require(all(total[k]<=budget[k] for k in METRICS),"seven aggregate diagnostic budget")
    actual=dict(ZERO);rows=[]
    for idx,group in enumerate(groups(owners)):
        cap={**ZERO,"subsets":1,"oracle_calls":1}
        for o in group:
            for k,v in peers[o].cost(payload).items():cap[k]+=v
        ws=SerialWorkspace(session="dev232-seven-diagnostic",episode=episode,
             attempt=f"{idx}-{_hash([_hash(grant),episode,group])}",population_sha256=grant["experiment_population_sha256"],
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
                    "seven signed local contribution")
            contributions[p.id]=y;forwards+=n;buffers+=b
        record=ws.finish()
        require(set(record["grants"])==set(record["consumed"]),"seven consumed grants")
        verify_decisions(decisions,record)
        usage={"subsets":1,"owner_steps":len(group),"native_forwards":forwards,"buffer_bytes":buffers,
               "activation_bytes":record["published_bytes"],"events":len(record["events"]),"oracle_calls":1}
        require(all(usage[k]<=cap[k] for k in METRICS),"seven local cost ceiling")
        for k in METRICS:actual[k]+=usage[k]
        rows.append({"members":list(group),"candidate":math.fsum(contributions.values()),"contributions":contributions,
                     "usage":usage,"workspace":record,"workspace_sha256":_hash(record),"consent":decisions})
    require(len(rows)==128 and actual["owner_steps"]==448 and all(actual[k]<=total[k] for k in METRICS),
            "seven full diagnostic coverage")
    return {"episode":episode,"payload_sha256":_hash(payload),"scores":scores,
            "self_activated":[o for o in owners if scores[o]>.35],"planned":total,"actual":actual,"attempts":rows}
