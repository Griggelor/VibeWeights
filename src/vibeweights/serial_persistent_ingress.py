"""Read-only persistent ingress/perception proposal after a completed learning segment.

Unknown numeric symbols are refused by the current encoder, not recorded as
native episodes. A proposal may reserve a neutral unused slot for a future
explicit revision; it is NOT authority to change the ABI, route, learn, or
admit a model. No labels, teacher, owner selection, or native allocation.
"""
from collections import defaultdict
import math

from .abi import ContractError
from .qwen3_fragments import _hash,_hex
from .managed_serial_application import _idle
from .serial_persistent_learning import LearningApplication
from .serial_persistent_runtime import _head_pin
from .serial_perception_migration import encode,slot,WIDTH
from .social_serial_context import native_payload
from .reachability_protocol import decode,structural_signature
from .social_serial import require

CONTRACT="serial-persistent-ingress-proposal-v1"
MAX_INPUTS=128
MIN_STRUCTURES=8
MAX_NEW_SYMBOLS=1


def inspect_ingress(registry,heads,payloads,*,seed,max_new_symbols=1):
    """Bounded numeric novelty and local graph ABI compatibility.

    This operator only knows the graph transport ABI; it cannot infer a
    semantic objective from an unknown symbol. Structurally opaque inputs
    are retained as observations, never treated as training examples.
    """
    require(type(seed) is int and 0<=seed<2**63 and type(max_new_symbols) is int
            and 0<=max_new_symbols<=MAX_NEW_SYMBOLS,"ingress host proposal bounds")
    require(type(payloads) is list and 1<=len(payloads)<=MAX_INPUTS,"ingress input window")
    require(type(registry) is dict and 1<=len(registry)<=WIDTH
            and all(type(k) is str and k.isdigit() and str(int(k))==k and 0<=int(k)<=1000000
                    and type(v) is int and 0<=v<WIDTH for k,v in registry.items())
            and len(set(registry.values()))==len(registry),"ingress registry integrity")
    require(type(heads) is dict and len(heads)>0 and all(
            len(w)==WIDTH and all(type(x) in (float,int) and math.isfinite(x) for x in w)
            for w,_,_,_ in heads.values()),"ingress exact finite head width")
    groups=defaultdict(list);known=[];observations=[]
    for i,p in enumerate(payloads):
        native_payload(p);key=str(p[0]);digest=_hash(p)
        if key in registry:
            z=encode(registry,p)
            require(z[registry[key]]==1. and sum(z)==1.,"ingress exact known perception")
            row={"index":i,"context":p[0],"payload_sha256":digest,"status":"KNOWN",
                 "structure":None,"native_episode":False}
            known.append(row)
        else:
            try:encode(registry,p)
            except ContractError as exc:
                require("perception unknown symbol requires explicit registry extension" in str(exc),
                        "ingress exact unknown-symbol refusal")
            else:raise ContractError("ingress unknown symbol unexpectedly encoded")
            try:
                n,e,_,_=decode(p[1:]);sig=structural_signature(n,e)
            except ContractError:sig=None
            row={"index":i,"context":p[0],"payload_sha256":digest,
                 "status":"UNKNOWN_REFUSED","structure":sig,"native_episode":False}
            groups[p[0]].append(row)
        observations.append(row)
    contexts=[]
    for symbol,rows in sorted(groups.items()):
        distinct={r["payload_sha256"] for r in rows}
        structures={r["structure"] for r in rows if r["structure"] is not None}
        contexts.append({"context":symbol,"observations":len(rows),"distinct_payloads":len(distinct),
                         "distinct_compatible_structures":len(structures),
                         "opaque_observations":sum(r["structure"] is None for r in rows),
                         "evidence_sha256":_hash(rows),
                         "candidate_for_perception_proposal":len(structures)>=MIN_STRUCTURES})
    projected=dict(registry);proposals=[];used=set(registry.values())
    for c in sorted(contexts,key=lambda x:_hash([seed,x["context"]])):
        if not c["candidate_for_perception_proposal"] or len(proposals)>=max_new_symbols:continue
        symbol=c["context"];free=[(slot(symbol)+i)%WIDTH for i in range(WIDTH)
                                  if (slot(symbol)+i)%WIDTH not in used]
        # An unexplained nonzero free-slot weight must never be repurposed.
        neutral=[i for i in free if all(w[i]==0. for w,_,_,_ in heads.values())]
        if not neutral:continue
        j=neutral[0];projected[str(symbol)]=j;used.add(j)
        proposals.append({"context":symbol,"slot":j,"evidence_sha256":c["evidence_sha256"],
                          "neutral_in_all_heads":True,"status":"PROPOSED_ONLY"})
    require(all(projected[k]==v for k,v in registry.items()),"ingress preserve every existing slot")
    return {"observations":observations,"known_observations":len(known),"contexts":contexts,
            "original_registry":dict(registry),"proposed_registry":projected,
            "proposed_impulse_sha256":_hash(["numeric-leading-symbol-registry-v1",projected]),
            "proposals":proposals,"heads_sha256":_head_pin(heads),
            "native_episodes":0,"native_allocations":0,"learning_authorized":False,
            "runtime_changed":False,"admission_authorized":False}


def plan_ingress(app,payloads,*,expected_checkpoint_sha256,expected_inputs_sha256,seed,max_new_symbols=1):
    """Bind the plan to a complete actual, cold learning checkpoint."""
    require(type(app) is LearningApplication and app.resources()["resident_bytes"]==0 and app._pop is None,
            "ingress exact cold learning application")
    _idle(app.live);_hex(expected_checkpoint_sha256);_hex(expected_inputs_sha256)
    require(app.checkpoint()==expected_checkpoint_sha256 and app._boundary["new_episodes"]==
            app._learning["max_new_episodes"],"ingress exact completed learning checkpoint")
    require(_hash(payloads)==expected_inputs_sha256,"ingress explicit input pin")
    require(_head_pin(app._current)==app._boundary["current_heads_sha256"],"ingress exact current head pin")
    observed=inspect_ingress(app._plan["migration"]["registry"],app._current,payloads,
                             seed=seed,max_new_symbols=max_new_symbols)
    require(app.checkpoint()==expected_checkpoint_sha256 and app.resources()["resident_bytes"]==0,
            "ingress source unchanged")
    return {"contract":CONTRACT,"session":app.session,"population_sha256":app._learning["population_sha256"],
            "learning_sha256":app._learning_pin,"checkpoint_sha256":expected_checkpoint_sha256,
            "boundary":app._boundary,"inputs_sha256":expected_inputs_sha256,"seed":seed,
            "max_new_symbols":max_new_symbols,**observed,
            "scope":"read-only numeric ingress compatibility and neutral-slot proposal, not competence or task identification"}
