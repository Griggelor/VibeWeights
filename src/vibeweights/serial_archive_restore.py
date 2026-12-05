"""Restore an archived serial population without constructing archived tensors.

The trusted host supplies the exact current checkpoint, independent pre-archive
source and selection audit. Validate historical evidence and file identity
before loading only the retained experts. No automatic reactivation.
"""
import hashlib
import json

from .abi import ContractError
from .environment import identifier
from .qwen3_fragments import _hash,_hex
from .native_material_registry import _root,_path
from .looped_wsp import pinned_file,REVISION
from .graph_wsp_stitch import CONTRACT as STITCH
from .managed_serial_application import (_idle,_get,_construct,_release,_resident,_weight_cap,
    validate_material,capture_material,IMPULSE)
from .managed_expanded_serial import _event
from .social_revisions import history
from .social_selection import residency_snapshot
from .social_learning import SocialPopulation
from .social_serial import FOUR_POLICY
from .social_serial_context import ArchivedContextWspPeer,TAGS
from .serial_archive import ArchivedSerialApplication,_archive_boundary,CHECKPOINT,CONTRACT,require
from .serial_selection_readback import read_serial_selection_evidence


def archived_descriptor(root,row):
    """Check compressed source bytes and bridge manifest/file hash, no tensor decoding."""
    require(row["kind"]=="receiver","serial restore archived receiver")
    p=_path(root,row["root"]);b=_path(root,row["bridge_root"]);prov=row["receiver_provenance"]
    for name in ("weights/networks/parity.json","weights/networks/parity.npz","LICENSE"):_path(p,name)
    cfg=pinned_file(p,"weights/networks/parity.json");blob=pinned_file(p,"weights/networks/parity.npz");pinned_file(p,"LICENSE")
    require(prov["revision"]==REVISION and prov["weights_sha256"]==hashlib.sha256(blob).hexdigest()
        and prov["config_sha256"]==hashlib.sha256(cfg).hexdigest(),"serial restore archived source pin")
    mf=_path(b,"manifest.json");wf=_path(b,"weights.safetensors")
    require(mf.stat().st_size<=8192 and 96<=wf.stat().st_size<=4096,"serial restore archived file bounds")
    raw=json.loads(mf.read_text(encoding="utf-8"));m=raw["manifest"]
    require(set(raw)=={"manifest","sha256"} and raw["sha256"]==row["bridge_sha256"]==_hash(m)
        and m["contract"]==STITCH and m["mode"] in ("paired","swapped")
        and m["receiver"]==prov["weights_sha256"] and m["weights_sha256"]==hashlib.sha256(wf.read_bytes()).hexdigest(),
        "serial restore archived bridge pin")
    require(row["artifact_sha256"]==_hash(["social-context-wsp-v1",row["id"],prov,row["bridge_sha256"],list(TAGS)]),
        "serial restore archived identity")
    return ArchivedContextWspPeer(row["id"],row["artifact_sha256"],row["bytes"])


def restore_archived(cooperation,session,checkpoint_sha256,*,source,audit,cases,evidence_oracle_id,
                     material_root,weight_budget_bytes,oracle_id,verifier_sha256):
    try:
        return _restore(cooperation,session,checkpoint_sha256,source,audit,cases,evidence_oracle_id,
            material_root,weight_budget_bytes,oracle_id,verifier_sha256)
    except ContractError:raise
    except (ValueError,TypeError,KeyError,IndexError,AttributeError,OSError) as e:
        raise ContractError("serial restore schema/material") from e


def _restore(cooperation,session,checkpoint_sha256,source,audit,cases,evidence_oracle_id,
             material_root,weight_budget_bytes,oracle_id,verifier_sha256):
    identifier(session);identifier(oracle_id);_hex(verifier_sha256);_idle(cooperation);_idle(source);_idle(audit)
    hosts=[cooperation,source,audit]
    paths=[h.db.execute("PRAGMA database_list").fetchone()[2] for h in hosts]
    require(len({id(h.db) for h in hosts})==3 and len(set(p for p in paths if p))==sum(bool(p) for p in paths),
        "serial restore distinct evidence hosts")
    db=cooperation.db;checkpoint=_get(cooperation,session,checkpoint_sha256)
    require(checkpoint["contract"]==CHECKPOINT and checkpoint["session"]==session,"serial restore checkpoint identity")
    chain=history(db,session);expansion,event_pin=_event(db,session,chain)
    state=residency_snapshot(db,session,chain)
    require(state==checkpoint["state"] and state["revision"]==1 and len(state["archived"])==1,
        "serial restore residency")
    owner=state["archived"][0]
    event_raw,event_sha=db.execute("SELECT event,sha FROM social_selection_events_v1 WHERE session=? AND revision=1",(session,)).fetchone()
    event=json.loads(event_raw);rid=event["report_id"]
    row=db.execute("SELECT report FROM social_selection_reports_v1 WHERE session=? AND id=?",(session,rid)).fetchone()
    require(row is not None,"serial restore authorization missing")
    report=json.loads(row[0])
    require(_hash(report)==rid==checkpoint["authorization_sha256"] and event_sha==state["sha256"]
        and report["contract"]==CONTRACT and report["owner"]==owner and report["oracle_id"]==oracle_id
        and report["verifier_sha256"]==verifier_sha256,"serial restore authorization/verifier")
    boundary=_archive_boundary(db,session,chain,expansion,report,state)
    require(boundary==checkpoint["boundary"],"serial restore stale checkpoint")
    proof=_get(cooperation,session,expansion["proof"]);materials=proof["materials"];root=_root(material_root)
    require(_hash(materials)==checkpoint["material_sha256"]==report["material_sha256"],
        "serial restore material pin")
    retained=[r for r in materials if r["id"]!=owner]
    need=sum(r["bytes"] for r in retained)
    require(need==report["projected_required_bytes"]<=_weight_cap(weight_budget_bytes)<=
        checkpoint["weight_budget_bytes"]==report["weight_budget_bytes"],"serial restore retained cap")
    validate_material(root,materials,receiver_count=3)
    archived=archived_descriptor(root,next(r for r in materials if r["id"]==owner))
    evidence=read_serial_selection_evidence(source,audit,session,report["evidence_sha256"],cases,
        dataset_sha256=report["dataset_sha256"],oracle_id=evidence_oracle_id)
    require(history(source.db,session)==chain and _get(source,session,expansion["proof"])==proof
        and evidence["source"]==report["source"] and evidence["records_sha256"]==report["records_sha256"]
        and evidence["owners"][owner]==report["owner_decision"]
        and evidence["exclusive_archive_sets"]==report["exclusive_archive_sets"],"serial restore original proof mismatch")
    # The archive boundary validates the exact original prefix; proof is independent.
    peers=[]
    try:
        peers=_construct(root,retained,weight_budget_bytes,receiver_count=2)
        require(capture_material(root,peers,receiver_count=2)==retained and sum(_resident(p) for p in peers)==need,
            "serial restore retained material")
        pop=SocialPopulation(cooperation,[*peers,archived],width=32,credit_policy=FOUR_POLICY,impulse_source_sha256=IMPULSE)
        require(pop.spec==chain[-1][0] and _archive_boundary(db,session,chain,expansion,report,state)==boundary,
            "serial restore population changed")
        return ArchivedSerialApplication(pop,session,chain,expansion,report,state)
    except BaseException:_release(peers);raise
