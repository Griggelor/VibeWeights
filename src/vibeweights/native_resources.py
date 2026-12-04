"""Bounded eager native residency, not a cognitive scheduler or physical VRAM cap.

A trusted exclusive owner calls at idle episode boundaries. The selection
journal decides which experts are retained. The plan counts owned persistent
weight payload (shared resources once), not temporary tensors or allocator
reservations. No automatic selection, CPU fallback, or artifact deletion.
"""
import platform
from time import perf_counter
import torch
from .abi import ContractError
from .graph_native_core import GraphNativeCore
from .graph_wsp_serial import GraphWspSerialCore
from .blind_fragment import BlindFragmentCore,_plan
from .looped_wsp_social import LoopedPortCore
from .olmicro_social import OlmicroPortCore
from .native_residency import trim_heterogeneous_residency
from .social_learning import SocialPopulation
from .social_selection import _source
from .execution_device import resolve_device
from .qwen3_fragments import _hash


def _bytes(n):
    if type(n) is not int or not 0<=n<2**63:raise ContractError("native resource byte count")
    return n


def _adapter(core):
    return _bytes(4*core.output_width*(core.feature_width+1))


def _groups(pop,session):
    if not isinstance(pop,SocialPopulation) or pop.db.in_transaction:
        raise ContractError("native resources require idle population")
    source=_source(pop,session)
    archived=set((source["residency"] or {}).get("archived",[]))
    groups={};unmanaged=[]
    for core in pop.cores.values():
        if isinstance(core,BlindFragmentCore):family,key="qwen",core.pool
        elif isinstance(core,LoopedPortCore):family,key="looped-wsp",core._kernel
        elif isinstance(core,OlmicroPortCore):family,key="olmicro",core._kernel
        elif isinstance(core,GraphNativeCore):family,key="graph-recurrent",core
        elif isinstance(core,GraphWspSerialCore):family,key="graph-wsp-serial",core
        else:unmanaged.append(core.id);continue
        groups.setdefault((family,key),[]).append(core)
    return source,archived,groups,sorted(unmanaged)


def _plan_resources(pop,session):
    source,archived,groups,unmanaged=_groups(pop,session)
    rows=[];devices={}
    for (family,key),owners in groups.items():
        live=[c for c in owners if c.id not in archived]
        if family=="qwen":
            if _hash(key.store.manifest)!=key.source_sha:raise ContractError("native resource source identity")
            device=str(key.store.device)
            entries=key.store.manifest
            blocks={i for c in live for a,b in _plan(key.store,c.m["plan"]) for i in range(a,b)}
            # Store source may be FP16/BF16; actual execution is FP32.
            if getattr(key,'q8_experimental',False):
                kernel_required=sum(_bytes(key.required_block_bytes(i)) for i in blocks)
            else:
                kernel_required=4*sum(_bytes(entries["blocks"][i]["parameters"]) for i in blocks)
            if live:kernel_required+=4*_bytes(entries["embedding"]["parameters"])
            kernel_current=key.weight_bytes()
        elif family in ("graph-recurrent","graph-wsp-serial"):
            device=str(key.device)
            kernel_required=key.required_weight_bytes if live else 0
            kernel_current=key.resident_weight_bytes()
        elif family=="olmicro":
            device=str(key.device)
            kernel_required=key.parameter_bytes if live else 0
            kernel_current=key.resident_weight_bytes()
        else:
            device=str(key.device)
            kernel_required=key.required_weight_bytes if live else 0
            kernel_current=key.parameter_bytes()
        adapter_required=sum(_adapter(c) for c in live) if family not in ("looped-wsp","graph-recurrent","graph-wsp-serial") else 0
        adapter_current=sum(c.adapter_bytes() for c in owners) if family not in ("looped-wsp","graph-recurrent","graph-wsp-serial") else 0
        required=_bytes(kernel_required+adapter_required);current=_bytes(kernel_current+adapter_current)
        total=devices.setdefault(device,{"required_bytes":0,"resident_bytes":0})
        total["required_bytes"]=_bytes(total["required_bytes"]+required)
        total["resident_bytes"]=_bytes(total["resident_bytes"]+current)
        rows.append({"family":family,"device":device,"owners":sorted(c.id for c in owners),
            **({"precision":"Q8","material":key.material_source([list(p) for c in live for p in c.m['plan']])}
               if family=='qwen' and getattr(key,'q8_experimental',False) else {}),
            "retained":sorted(c.id for c in live),"archived":sorted(c.id for c in owners if c.id in archived),
            "kernel_required_bytes":kernel_required,"adapter_required_bytes":adapter_required,
            "required_bytes":required,"resident_bytes":current})
    report={"contract":"managed-native-weight-budget-v1","source":source,
            "devices":dict(sorted(devices.items())),"groups":rows,"unmanaged":unmanaged,
            "active_unmanaged":sorted(set(unmanaged)-archived),
            "scope":"owned persistent native weights/indices/adapters only; excludes workspaces, recurrent state, heads, tokenizer, allocator overhead and unmanaged providers"}
    return report,groups,archived


def plan_native_resources(pop,session):
    """Read-only plan; no allocations of model weights and no selection change."""
    return _plan_resources(pop,session)[0]


def device_memory_snapshot(request):
    """Backend-reported allocator/driver values, NOT physical UMA/VRAM usage."""
    d=resolve_device(request)
    report={"device":str(d),"platform":platform.platform(),"torch":str(torch.__version__),
            "hip":torch.version.hip,"cuda":torch.version.cuda,
            "scope":"backend allocator and reported device memory only; physical UMA not measured"}
    if d.type=="cuda":
        torch.cuda.synchronize(d)
        free,total=torch.cuda.mem_get_info(d)
        report.update(device_name=torch.cuda.get_device_name(d),reported_free_bytes=int(free),
            reported_total_bytes=int(total),allocated_bytes=int(torch.cuda.memory_allocated(d)),
            reserved_bytes=int(torch.cuda.memory_reserved(d)),
            peak_allocated_bytes=int(torch.cuda.max_memory_allocated(d)))
    return report


def prepare_native_resources(pop,session,*,budgets,allow_unmanaged=False):
    """Check all device caps BEFORE trim/load, then reconstruct the retained set.

    Caps apply to steady owned payload, not transient/physical memory. An
    I/O/device failure may leave partial physical preparation; selection and
    artifact history are unchanged and preparation can be retried at idle.
    """
    before,groups,archived=_plan_resources(pop,session)
    if type(allow_unmanaged) is not bool or type(budgets) is not dict:
        raise ContractError("native resource budget contract")
    if set(budgets)!=set(before["devices"]) or any(type(v) is not int or not 0<=v<2**63 for v in budgets.values()):
        raise ContractError("native resource exact device budgets required")
    if before["active_unmanaged"] and not allow_unmanaged:
        raise ContractError("native resource unmanaged active providers")
    for d,v in before["devices"].items():
        if v["required_bytes"]>budgets[d]:raise ContractError("native resource budget exceeded on "+d)
    telemetry_before={d:device_memory_snapshot(d) for d in budgets}
    start=perf_counter()
    trim=trim_heterogeneous_residency(pop,session)
    for (family,key),owners in groups.items():
        live=[c for c in owners if c.id not in archived]
        if not live:continue
        if family=="qwen":key.ensure_plans([c.m["plan"] for c in live])
        for c in live:c.assert_live()
    after=plan_native_resources(pop,session)
    if before["source"]!=after["source"] or before["devices"].keys()!=after["devices"].keys():
        raise ContractError("native resource source changed")
    for d,v in after["devices"].items():
        if v["required_bytes"]!=before["devices"][d]["required_bytes"] or v["resident_bytes"]!=v["required_bytes"] or v["resident_bytes"]>budgets[d]:
            raise ContractError("native resource resident accounting mismatch on "+d)
    return {"status":"PREPARED","budgets":dict(budgets),"before":before,"trim":trim,"after":after,
            "telemetry_before":telemetry_before,"telemetry_after":{d:device_memory_snapshot(d) for d in budgets},
            "elapsed_seconds":perf_counter()-start}
