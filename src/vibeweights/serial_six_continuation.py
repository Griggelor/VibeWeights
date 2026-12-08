"""Reusable bounded continuation of the evolved six-owner social state.

No topology change, source rewrite, implicit grant or unbounded growth.
A segment is an independently authorized successor of a fully exhausted
cold predecessor, retaining its exact evolved head bases and history.
Numbered journal namespaces are derived from the verified lineage, never
from an arbitrary SQL identifier. Every predecessor remains mandatory.
"""
from pathlib import Path
from .qwen3_fragments import _hash,_hex
from .environment import identifier
from .managed_serial_application import _idle
from .serial_perception_migration import encode
from .serial_persistent_revision import MAX_ROWS
from .serial_persistent_runtime import _head_pin
from .serial_six_runtime import SixRuntime,baseline_guard
from .serial_six_plasticity import (SixPlasticity,MUTABLE,MAX_SEGMENT,MAX_STEPS,SCHEMA,
                                    EVENT,JOURNAL,HEAD,STEPS)
from .social_serial import require

CONTRACT="serial-six-continuation-v1"
MAX_ORDINAL=8
MAX_CHAIN_EPISODES=MAX_ORDINAL*MAX_SEGMENT
_RECOVERY=object()


def namespace(ordinal):
    require(type(ordinal) is int and 2<=ordinal<=MAX_ORDINAL,"six continuation bounded ordinal")
    suffixes=("grant","checkpoints","head","steps")
    tables=tuple(f"serial_six_segment_{ordinal:02d}_{name}_v1" for name in suffixes)
    schema={new:SCHEMA[old].replace("CREATE TABLE "+old+"(","CREATE TABLE "+new+"(",1)
            for old,new in zip((EVENT,JOURNAL,HEAD,STEPS),tables)}
    return tables,schema


def schedule_for(rows,mutable_owners):
    require(type(rows) is list and 1<=len(rows)<=MAX_SEGMENT and type(mutable_owners) is list
            and mutable_owners==sorted(set(mutable_owners)) and set(mutable_owners)<=set(MUTABLE),
            "six continuation bounded schedule and mutable owners")
    out=[];held=False;practice=0
    for r in rows:
        require(type(r) is dict and set(r)=={"episode","payload","seed","learn"} and type(r["payload"]) is list
                and type(r["seed"]) is int and 0<=r["seed"]<2**63 and type(r["learn"]) is bool,
                "six continuation exact schedule row")
        identifier(r["episode"])
        if r["learn"]:
            require(not held and bool(mutable_owners),"six continuation no learning after held or without authority")
            practice+=1
        else:held=True
        out.append({"episode":r["episode"],"payload_sha256":_hash(r["payload"]),"seed":r["seed"],"learn":r["learn"]})
    require(held and practice<=104 and bool(practice)==bool(mutable_owners)
            and len({r["episode"] for r in out})==len(out),"six continuation bounded practice and frozen held suffix")
    return out


def _lineage(prior):
    """Return exact segment predecessors (newest first) and frozen root."""
    chain=[];seen=set();p=prior
    while type(p) in (SixContinuation,SixPlasticity):
        require(id(p) not in seen and len(chain)<MAX_ORDINAL,"six continuation finite lineage")
        seen.add(id(p));chain.append(p)
        p=p.prior
    require(type(p) is SixRuntime and len(chain)>=1 and type(chain[-1]) is SixPlasticity
            and all(type(x) is SixContinuation for x in chain[:-1]),"six continuation exact runtime lineage")
    for ordinal,x in enumerate(reversed(chain),1):
        if ordinal>1:
            require(x.grant["ordinal"]==ordinal and x.grant["contract"]==CONTRACT
                    and x.grant["prior_grant_sha256"]==x.prior.pin
                    and x.grant["prior_checkpoint_sha256"]==x.prior._current,
                    "six continuation exact predecessor ancestry")
        else:require(x.grant["contract"]=="serial-six-plasticity-segment-v1","six continuation exact v1 genesis")
        require(x.pop is None and x.peer is None and x.count==len(x.grant["schedule"]),
                "six continuation predecessor exhausted and cold")
    require(p.pop is None and p.peer is None and p.resources()["resident_bytes"]==0,
            "six continuation frozen root cold")
    return chain,p


def plan_continuation(prior,rows,*,mutable_owners,expected_prior_checkpoint_sha256,authority_sha256,
                      verifier_sha256,oracle_id):
    require(type(prior) in (SixPlasticity,SixContinuation),"six continuation exact learned predecessor")
    for h in (expected_prior_checkpoint_sha256,authority_sha256,verifier_sha256):_hex(h)
    identifier(oracle_id);_idle(prior.live)
    chain,root=_lineage(prior)
    ordinal=len(chain)+1;namespace(ordinal)
    require(prior.checkpoint()==expected_prior_checkpoint_sha256 and prior.resources()["resident_bytes"]==0,
            "six continuation exact cold predecessor checkpoint")
    require(oracle_id not in {x.grant["oracle_id"] for x in (*chain,root)},
            "six continuation independent new verifier identity")
    schedule=schedule_for(rows,mutable_owners)
    cumulative=sum(len(x.grant["schedule"]) for x in chain)+len(schedule)
    require(cumulative<=MAX_CHAIN_EPISODES,"six continuation cumulative episode cap")
    for r in rows:
        encode(prior.grant["registry"],r["payload"])
        require(prior.live.db.execute("SELECT 1 FROM social_episodes_v1 WHERE session=? AND episode=?",
                    (prior.session,r["episode"])).fetchone() is None,"six continuation unused episode identity")
    guard=baseline_guard(prior.live.db,extension_schema={})
    steps=sum(r["learn"] for r in schedule)*len(mutable_owners)*6
    # Reserve worst-case row growth (receipt + up to64 workspaces + step
    # journal + checkpoint; event/head/genesis). Byte cap remains fail-closed
    # at every atomic commit; no assertion of physical memory capacity.
    require(guard["rows"]+len(schedule)*66+steps+3<=MAX_ROWS,"six continuation projected row cap")
    require(steps<=MAX_STEPS,"six continuation local step cap")
    evolved=_head_pin(prior.current_heads)
    return {**prior.grant,"contract":CONTRACT,"ordinal":ordinal,"mode":"plastic" if mutable_owners else "frozen",
            "prior_grant_sha256":prior.pin,"prior_checkpoint_sha256":expected_prior_checkpoint_sha256,
            "heads_sha256":evolved,"baseline_guard":guard,"authority_sha256":authority_sha256,
            "verifier_sha256":verifier_sha256,"oracle_id":oracle_id,"schedule":schedule,
            "learning_authorized":bool(mutable_owners),"mutable_owners":list(mutable_owners),
            "max_head_updates":steps,"cumulative_segment_episodes":cumulative}


class SixContinuation(SixPlasticity):
    """Same native machinery and atomic SGD contract, parameterized segment."""
    def __init__(self,live,prior,rows,grant,*,expected_grant_sha256,verifier_sha256,verifier,
                 expected_checkpoint_sha256=None,_recovery=None):
        _idle(live);_hex(expected_grant_sha256)
        require(callable(verifier) and _hash(grant)==expected_grant_sha256
                and grant==plan_continuation(prior,rows,mutable_owners=grant["mutable_owners"],
                   expected_prior_checkpoint_sha256=grant["prior_checkpoint_sha256"],authority_sha256=grant["authority_sha256"],
                   verifier_sha256=verifier_sha256,oracle_id=grant["oracle_id"]),
                "six continuation exact explicit successor grant")
        self.tables,self.extension_schema=namespace(grant["ordinal"])
        chain,root=_lineage(prior)
        require(_head_pin(prior.current_heads)==grant["heads_sha256"],"six continuation evolved head basis")
        if _recovery is not None:
            require(type(_recovery) is tuple and len(_recovery)==3 and _recovery[0] is _RECOVERY
                    and expected_checkpoint_sha256 is not None,"six continuation exact recovery authority")
        self._initialize(live,prior,rows,grant,expected_grant_sha256,verifier,expected_checkpoint_sha256,
                         bases=prior.current_heads,ancestors=tuple(x.live for x in (*chain,root)),
                         recovery=None if _recovery is None else _recovery[1:])

    @classmethod
    def recover_one(cls,live,prior,rows,grant,*,expected_grant_sha256,verifier_sha256,verifier,
                    previous_checkpoint_sha256,episode,payload):
        """Recover exactly one committed operation after a lost response.

        The preceding external checkpoint and intended payload are mandatory.
        Never accept a multi-step jump or create a missing journal.
        """
        _hex(previous_checkpoint_sha256);identifier(episode)
        require(type(payload) is list,"six continuation exact recovery payload")
        app=cls(live,prior,rows,grant,expected_grant_sha256=expected_grant_sha256,
                verifier_sha256=verifier_sha256,verifier=verifier,
                expected_checkpoint_sha256=previous_checkpoint_sha256,
                _recovery=(_RECOVERY,episode,_hash(payload)))
        return app,app.replay(episode)
