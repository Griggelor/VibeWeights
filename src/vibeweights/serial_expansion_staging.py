"""Cold descriptor and explicit budgeted construction of a fourth receiver.

Limited to the already pinned CPU WSP reference family. The original
managed parent remains unchanged. This is staging, not authorization:
a prepared candidate still needs independent actual qualification.
Cap measures persistent owned tensors/indices/bridge only, not temporary
file parsing, allocator peaks or physical GPU/UMA occupancy.
"""
from copy import deepcopy

from .abi import ContractError
from .environment import identifier
from .native_material_registry import _path
from .qwen3_fragments import _hash,_hex
from .looped_wsp import LoopedParityCore
from .graph_wsp_stitch import Stitch
from .social_serial_context import ContextWspPeer,TAGS
from .managed_serial_application import (ManagedSerialApplication,_idle,_weight_cap,
    _boundary,_qualification_check,_size,_resident,_release,validate_material,capture_material)


def require(ok,why):
    if not ok:raise ContractError(why)


def _parent(app):
    require(type(app) is ManagedSerialApplication,"serial staging managed parent")
    _idle(app.cooperation)
    resources=app.resources()
    require(app._pop is not None and resources["resident_bytes"]==resources["required_bytes"],
        "serial staging prepared parent")
    _qualification_check(app.cooperation,app.session,app.root,app._materials,app._qualification)
    source=_boundary(app.cooperation.db,app.session,app._spec)
    require(capture_material(app.root,app._pop.cores.values())==app._materials,
        "serial staging exact parent material")
    refs=[r for r in app._materials if r["kind"]=="receiver"]
    require(len(refs)==2 and refs[0]["bytes"]==refs[1]["bytes"] and
        refs[0]["receiver_provenance"]==refs[1]["receiver_provenance"],
        "serial staging pinned common receiver family")
    return source,resources,refs[0]


def describe_expansion_candidate(app,owner,*,receiver_root,bridge_root,bridge_sha256):
    """Cold descriptor, no new model allocation, using pinned parent family.

    Paths are relative to the same material root. The host can supply a
    separate compatible bridge, but its pin is verified at construction.
    Same immutable files may be shared; execution tensors must be owned
    independently. No claim of independently acquired weights.
    """
    identifier(owner);_hex(bridge_sha256)
    source,resources,ref=_parent(app)
    require(owner not in app._spec["cores"],"serial staging new owner")
    _path(app.root,receiver_root);_path(app.root,bridge_root)
    provenance=deepcopy(ref["receiver_provenance"])
    row={"id":owner,"kind":"receiver","root":receiver_root,"bridge_root":bridge_root,
        "bridge_sha256":bridge_sha256,"receiver_provenance":provenance,"bytes":ref["bytes"],
        "artifact_sha256":_hash(["social-context-wsp-v1",owner,provenance,bridge_sha256,list(TAGS)])}
    rows=sorted([*app._materials,row],key=lambda r:r["id"])
    total=validate_material(app.root,rows,receiver_count=3)
    require(total==resources["required_bytes"]+ref["bytes"],"serial staging byte accounting")
    return {"contract":"serial-four-cold-candidate-v1","parent_source":source,
        "parent_qualification":app._qualification,"candidate":row,"required_bytes":total}


def _preflight(app,descriptor,weight_budget_bytes):
    require(type(descriptor) is dict and set(descriptor)=={"contract","parent_source",
        "parent_qualification","candidate","required_bytes"} and descriptor["contract"]=="serial-four-cold-candidate-v1",
        "serial staging descriptor")
    row=descriptor["candidate"]
    require(type(row) is dict and set(row)=={"id","kind","root","bridge_root","bridge_sha256",
        "receiver_provenance","bytes","artifact_sha256"},"serial staging candidate schema")
    current=describe_expansion_candidate(app,row["id"],receiver_root=row["root"],
        bridge_root=row["bridge_root"],bridge_sha256=row["bridge_sha256"])
    require(current==descriptor,"serial staging stale or changed descriptor")
    require(current["required_bytes"]<=_weight_cap(weight_budget_bytes),
        "serial staging projected weight cap")
    return current


def prepare_expansion_candidate(app,descriptor,*,weight_budget_bytes):
    """Refuse projected owned weight cap before either native constructor."""
    current=_preflight(app,descriptor,weight_budget_bytes)
    row=current["candidate"];receiver=None;bridge=None;peer=None
    try:
        receiver=LoopedParityCore(_path(app.root,row["root"]),device="cpu")
        require(receiver.provenance==row["receiver_provenance"] and
            receiver.required_weight_bytes+96==row["bytes"],"serial staging receiver identity")
        bridge=Stitch(_path(app.root,row["bridge_root"]),expected_sha256=row["bridge_sha256"],receiver=receiver)
        peer=ContextWspPeer(row["id"],receiver,bridge)
        require(peer.artifact_sha256==row["artifact_sha256"] and _resident(peer)==_size(peer)==row["bytes"],
            "serial staging exact candidate")
        peers=[*app._pop.cores.values(),peer]
        require(capture_material(app.root,peers,receiver_count=3)==sorted([*app._materials,row],key=lambda r:r["id"]),
            "serial staging reconstructed material")
        require(_boundary(app.cooperation.db,app.session,app._spec)==current["parent_source"],
            "serial staging parent unchanged")
        return peer
    except BaseException:
        if peer is not None:_release([peer])
        else:
            if bridge is not None:bridge.t.clear()
            if receiver is not None:receiver.release_weights()
        raise
