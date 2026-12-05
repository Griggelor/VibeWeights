"""Proof-bound collision-free bounded numerical perception plan.

A perceptual slot distinguishes leading numerical symbols, not tasks or
owners. The registry is built only from actual exposure and update history.
Never split a learned collision by guessing or duplicate learned weights
into a new context. This module does not change the live impulse ABI.
"""
from collections import defaultdict,Counter
import json
from .qwen3_fragments import _hash
from .social_serial import require
from .social_serial_context import impulse,native_payload
from .serial_inherited_assimilation import capture_snapshot,validate_snapshot
from .serial_local_variation import _context

CONTRACT="serial-perception-migration-plan-v1"
WIDTH=32


def slot(symbol):
    require(type(symbol) is int and 0<=symbol<=1000000,"perception numeric symbol")
    return int(_hash(["leading-symbol-v1",symbol])[:8],16)%WIDTH


def allocate(observed,updated):
    observed=set(observed);updated=set(updated)
    require(updated<=observed and len(observed)<=WIDTH,"perception capacity")
    for s in observed:slot(s)
    groups=defaultdict(list)
    for s in sorted(updated):groups[slot(s)].append(s)
    require(all(len(v)==1 for v in groups.values()),"perception ambiguous learned collision")
    # Old learned symbols retain their exact slot. New symbols have no
    # historical weights; allocate deterministically without owner/task data.
    registry={str(s):slot(s) for s in sorted(updated)}
    used=set(registry.values())
    for s in sorted(observed-updated,key=lambda s:(_hash(["perception-slot-order-v1",s]),s)):
        j=next((slot(s)+i)%WIDTH for i in range(WIDTH) if (slot(s)+i)%WIDTH not in used)
        registry[str(s)]=j;used.add(j)
    return registry


def encode(registry,payload):
    native_payload(payload)
    require(type(registry) is dict and len(registry)<=WIDTH and
        all(type(i) is int and 0<=i<WIDTH for i in registry.values())
        and len(set(registry.values()))==len(registry),"perception registry integrity")
    key=str(payload[0])
    require(key in registry,"perception unknown symbol requires explicit registry extension")
    z=[0.]*WIDTH;z[registry[key]]=1.;return z


def plan(source,session,checkpoint,authorization_sha256,*,expected_snapshot_sha256):
    snap=capture_snapshot(source,session,checkpoint,authorization_sha256)
    validate_snapshot(snap,expected_snapshot_sha256)
    observed=Counter();updated=Counter();evidence=[]
    for ep,raw,pin in source.db.execute("SELECT episode,receipt,receipt_sha FROM social_episodes_v1 "
        "WHERE session=? ORDER BY rowid",(session,)):
        rr=json.loads(raw);require(_hash(rr)==pin and rr["episode"]==ep,"perception exact receipt")
        p=rr["payload"];native_payload(p);s=p[0]
        require(rr["impulse"]==impulse(p,"histogram"),"perception exact historical impulse")
        observed[s]+=1
        if rr["updates"]:
            updated[s]+=1;evidence.append([ep,pin,s,len(rr["updates"])])
    require(sum(observed.values())==snap["boundary"]["episodes"]
        and sum(e[3] for e in evidence)==snap["boundary"]["head_revisions"],
        "perception complete historical update evidence")
    registry=allocate(observed,updated);reserved={slot(s) for s in updated}
    heads=[]
    for row in snap["heads"]:
        w=row["weights"]
        require(all(v==0. for i,v in enumerate(w) if i not in reserved),
            "perception unexplained learned weight")
        # No splitting or copying a learned weight to a new symbol.
        new=[0.]*WIDTH
        for s in updated:new[registry[str(s)]]=w[slot(s)]
        require(all(new[registry[str(s)]]==w[slot(s)] for s in updated)
            and all(new[registry[str(s)]]==0. for s in observed.keys()-updated.keys()),
            "perception exact old and neutral new scores")
        heads.append({"owner":row["owner"],"peer":row["peer"],"source_revision":row["revision"],
            "source_sha256":row["sha256"],"weights":new})
    collisions=defaultdict(list)
    for s in sorted(observed):collisions[slot(s)].append(s)
    require(_context(source,session,checkpoint,authorization_sha256)[2]==snap["boundary"],
        "perception source changed")
    return {"contract":CONTRACT,"session":session,"checkpoint":checkpoint,
        "snapshot_sha256":expected_snapshot_sha256,"observed":{str(k):v for k,v in sorted(observed.items())},
        "updated":{str(k):v for k,v in sorted(updated.items())},"update_evidence_sha256":_hash(evidence),
        "old_collisions":{str(k):v for k,v in sorted(collisions.items()) if len(v)>1},
        "registry":registry,"heads":heads,"new_impulse_sha256":_hash(["numeric-leading-symbol-registry-v1",registry]),
        "runtime_changed":False,"admission_authorized":False}
