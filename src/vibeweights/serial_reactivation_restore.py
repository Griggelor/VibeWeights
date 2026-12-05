"""Cold restoration of an explicitly reactivated reference population.

Revalidate the complete current journal and the original archived checkpoint's
independent evidence. No new selection event or implicit allocation. All four
native peers are reconstructed only after proof and full-cap validation.
"""
import json

from .abi import ContractError
from .environment import identifier
from .qwen3_fragments import _hash,_hex
from .native_material_registry import _root,_path
from .factory import digest
from .managed_serial_application import (_idle,_get,_construct,_release,_resident,_weight_cap,
    validate_material,capture_material,IMPULSE)
from .managed_expanded_serial import _event
from .social_revisions import history
from .social_selection import residency_snapshot
from .social_learning import SocialPopulation
from .social_serial import FOUR_POLICY
from .serial_archive_restore import archived_descriptor
from .serial_archive import _archive_boundary,require
from .serial_reactivation import (_journal,_reactivated_boundary,ReactivatedSerialApplication,
    CHECKPOINT,CONTRACT)
from .serial_reactivation_evidence import _separate
from .serial_reactivation_readback import read_reactivation_evidence,_episodes


def _material_preflight(root,materials,cap):
    """Check all exact disk material pins before any native construction."""
    require(validate_material(root,materials,receiver_count=3)<=_weight_cap(cap),
        "reactivated restore full material cap")
    for row in materials:
        if row["kind"]=="receiver":
            archived_descriptor(root,row)
        else:
            g=_path(root,row["root"]);mf=_path(g,"manifest.json");wf=_path(g,"weights.safetensors")
            require(mf.is_file() and mf.stat().st_size<=32768 and wf.is_file()
                and wf.stat().st_size<=cap+32768,"reactivated restore graph file bounds")
            raw=json.loads(mf.read_text(encoding="utf-8"));m=raw["manifest"]
            require(set(raw)=={"manifest","sha256"} and raw["sha256"]==row["material_sha256"]==_hash(m)
                and m["contract"] in ("direct-recurrent-reachability-v1","trained-recurrent-local-gates-v1")
                and wf.stat().st_size==m["file_bytes"] and digest(wf)==m["weights_sha256"],
                "reactivated restore graph material pin")


def restore_reactivated(cooperation,session,checkpoint_sha256,*,archived_source,source,selection_audit,
    archive_audit,full_audit,utility_cases,selection_cases,evidence_oracle_id,utility_oracle_id,
    material_root,weight_budget_bytes,oracle_id,verifier_sha256,policy_sha256,readback_sha256):
    try:
        return _restore(cooperation,session,checkpoint_sha256,archived_source,source,selection_audit,
            archive_audit,full_audit,utility_cases,selection_cases,evidence_oracle_id,utility_oracle_id,
            material_root,weight_budget_bytes,oracle_id,verifier_sha256,policy_sha256,readback_sha256)
    except ContractError:raise
    except (ValueError,TypeError,KeyError,IndexError,AttributeError,OSError) as e:
        raise ContractError("reactivated restore schema/material") from e


def _restore(cooperation,session,pin,archived_source,source,selection_audit,archive_audit,full_audit,
    utility_cases,selection_cases,evidence_oracle_id,utility_oracle_id,material_root,cap,oracle_id,
    verifier_sha256,policy_sha256,readback_sha256):
    identifier(session);identifier(oracle_id)
    for h in (pin,verifier_sha256,policy_sha256,readback_sha256):_hex(h)
    _separate([cooperation,archived_source,source,selection_audit,archive_audit,full_audit],[])
    db=cooperation.db;cp=_get(cooperation,session,pin)
    require(cp["contract"]==CHECKPOINT and cp["session"]==session,"reactivated restore checkpoint identity")
    chain=history(db,session);expansion,event_pin=_event(db,session,chain)
    state=residency_snapshot(db,session,chain)
    require(state==cp["state"] and state["revision"]==2 and not state["archived"] and not state["important"],
        "reactivated restore final residency")
    first,first_pin,auth=_journal(db,session,1);event,event_sha,report=_journal(db,session,2)
    require(report["contract"]==CONTRACT and event_sha==state["sha256"] and _hash(report)==cp["authorization_sha256"]
        and report["oracle_id"]==oracle_id and report["verifier_sha256"]==verifier_sha256
        and report["policy_sha256"]==policy_sha256 and report["readback_sha256"]==readback_sha256,
        "reactivated restore external authority pins")
    boundary=_reactivated_boundary(db,session,chain,expansion,report,state)
    require(boundary==cp["boundary"],"reactivated restore stale checkpoint")
    proof=_get(cooperation,session,expansion["proof"]);materials=proof["materials"];root=_root(material_root)
    require(_hash(materials)==report["material_sha256"]==cp["material_sha256"],"reactivated restore material pin")
    full=sum(r["bytes"] for r in materials)
    require(full==report["required_bytes"]<=_weight_cap(cap)<=cp["weight_budget_bytes"]
        ==report["weight_budget_bytes"],"reactivated restore full cap")
    _material_preflight(root,materials,cap)
    # The original archived checkpoint is independently supplied, not obtained
    # by deleting later journal events from the current source.
    archived_cp=_get(archived_source,session,report["archived_checkpoint_sha256"])
    oldstate=report["source"]["residency"]
    require(history(archived_source.db,session)==chain and _event(archived_source.db,session,chain)==(expansion,event_pin)
        and _get(archived_source,session,expansion["proof"])==proof
        and _journal(archived_source.db,session,1)==(first,first_pin,auth)
        and archived_cp==_get(cooperation,session,report["archived_checkpoint_sha256"])
        and residency_snapshot(archived_source.db,session,chain)==oldstate
        and _archive_boundary(archived_source.db,session,chain,expansion,auth,oldstate)==report["source"]
        and _episodes(db,session)[:report["source"]["episodes"]]==_episodes(archived_source.db,session),
        "reactivated restore exact archived source")
    evidence=read_reactivation_evidence(archived_source,source,selection_audit,archive_audit,full_audit,session,
        report["utility_sha256"],utility_cases,checkpoint_sha256=report["archived_checkpoint_sha256"],
        dataset_sha256=report["readback"]["dataset_sha256"],selection_cases=selection_cases,
        evidence_oracle_id=evidence_oracle_id,oracle_id=utility_oracle_id,verifier_sha256=verifier_sha256)
    require(evidence==report["readback"] and _hash(evidence)==readback_sha256
        and _get(full_audit,session,report["utility_sha256"])==report["utility"],
        "reactivated restore actual independent evidence")
    peers=[]
    try:
        peers=_construct(root,materials,cap,receiver_count=3)
        require(capture_material(root,peers,receiver_count=3)==materials
            and sum(_resident(p) for p in peers)==full,"reactivated restore full material")
        pop=SocialPopulation(cooperation,peers,width=32,credit_policy=FOUR_POLICY,impulse_source_sha256=IMPULSE)
        require(pop.spec==chain[-1][0] and _reactivated_boundary(db,session,chain,expansion,report,state)==boundary,
            "reactivated restore changed source")
        return ReactivatedSerialApplication(pop,session,chain,expansion,report,state)
    except BaseException:_release(peers);raise
