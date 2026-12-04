"""Idle-boundary reference release across the three admitted native families.

Only the persisted, independently verified selection state is authoritative.
One trusted exclusive owner per pool/kernel; never deletes source files.
This is lazy rehydration, not a physical allocator or global budget manager.
"""
from .abi import ContractError
from .graph_native_core import GraphNativeCore
from .graph_wsp_serial import GraphWspSerialCore
from .blind_fragment import BlindFragmentCore
from .blind_residency import trim_blind_residency
from .looped_wsp_social import LoopedPortCore
from .olmicro_social import OlmicroPortCore
from .social_learning import SocialPopulation
from .social_selection import _source,apply_selection


def trim_heterogeneous_residency(pop,session):
    if not isinstance(pop,SocialPopulation) or pop.db.in_transaction:
        raise ContractError("native residency requires idle population")
    source=_source(pop,session)
    archived=set((source["residency"] or {}).get("archived",[]))
    blind=trim_blind_residency(pop,session)
    groups={}
    unmanaged=[]
    for core in pop.cores.values():
        if isinstance(core,LoopedPortCore):family="looped-wsp"
        elif isinstance(core,OlmicroPortCore):family="olmicro"
        elif isinstance(core,GraphNativeCore):
            groups.setdefault(("graph-recurrent",core),[]).append(core);continue
        elif isinstance(core,GraphWspSerialCore):
            groups.setdefault(("graph-wsp-serial",core),[]).append(core);continue
        elif isinstance(core,BlindFragmentCore):continue
        else:
            unmanaged.append(core.id);continue
        groups.setdefault((family,core._kernel),[]).append(core)
    reports=[]
    for (family,kernel),cores in groups.items():
        size=kernel.parameter_bytes if family=="looped-wsp" else kernel.resident_weight_bytes
        before=size()
        adapters_before=sum(c.adapter_bytes() for c in cores) if family=="olmicro" else 0
        live=[c for c in cores if c.id not in archived]
        if family=="olmicro":
            for core in cores:
                if core.id in archived:core.release_adapter()
        if not live:kernel.release_weights()
        reports.append({"family":family,"device":str(kernel.device),
             "owners":sorted(c.id for c in cores),"archived":sorted(c.id for c in cores if c.id in archived),
             "retained":sorted(c.id for c in live),"kernel_before_bytes":before,"kernel_after_bytes":size(),
             "adapter_before_bytes":adapters_before,
             "adapter_after_bytes":sum(c.adapter_bytes() for c in cores) if family=="olmicro" else 0})
    return {"state":source["residency"],"blind":blind,"native":reports,"unmanaged":sorted(unmanaged),
            "before_bytes":blind["before_bytes"]+sum(r["kernel_before_bytes"]+r["adapter_before_bytes"] for r in reports),
            "after_bytes":blind["after_bytes"]+sum(r["kernel_after_bytes"]+r["adapter_after_bytes"] for r in reports),
            "scope":"owned reference payload only; no physical VRAM/UMA, eager residency or allocator claim"}


def apply_and_trim_heterogeneous(pop,session,report_id,*,expected_revision):
    state=apply_selection(pop,session,report_id,expected_revision=expected_revision)
    return {"state":state,"residency":trim_heterogeneous_residency(pop,session)}
