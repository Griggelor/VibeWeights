"""Bounded local variation requests from frozen serial experience.

This is experimental staging, not competence-gap detection or admission.
Only the existing full FP32 graph mutation operator is supported here.
The receipt labels, payloads and oracles are never passed to the mutator.
"""
import json
import shutil
import tempfile
from pathlib import Path
import torch
from safetensors.torch import load_file,save_file

from .abi import ContractError
from .environment import identifier
from .qwen3_fragments import _hash,_hex,_write
from .factory import digest
from .native_material_registry import _root,_path
from .managed_serial_application import _idle,_get,_episode,_weight_cap
from .managed_expanded_serial import _event
from .social_revisions import history
from .social_selection import residency_snapshot
from .serial_reactivation import _journal,_reactivated_boundary,CHECKPOINT
from .serial_reactivation_restore import _material_preflight
from .managed_serial_retention import _signature
from .graph_full_reproduction import architecture,MAX_FILE,STATUS
from .full_expert_mutation import mutate_tensor,rms,_seed,RATE
from .social_serial import require

CONTRACT="serial-local-variation-request-v1"
MATERIAL="serial-graph-experimental-variation-v1"
MIN_EXPERIENCE=8
WINDOW=64
MAX_BIRTHS=1


def _context(host,session,checkpoint,authorization):
    _idle(host);identifier(session);_hex(checkpoint);_hex(authorization)
    db=host.db;cp=_get(host,session,checkpoint)
    require(cp["contract"]==CHECKPOINT and cp["session"]==session and cp["authorization_sha256"]==authorization,
        "serial variation checkpoint/authority")
    chain=history(db,session);expansion,_=_event(db,session,chain);state=residency_snapshot(db,session,chain)
    _,_,report=_journal(db,session,2)
    require(state==cp["state"] and state["revision"]==2 and not state["archived"] and not state["important"]
        and _hash(report)==authorization,"serial variation current reactivated source")
    boundary=_reactivated_boundary(db,session,chain,expansion,report,state)
    require(boundary==cp["boundary"],"serial variation stale checkpoint")
    materials=_get(host,session,expansion["proof"])["materials"]
    require(_hash(materials)==cp["material_sha256"]==report["material_sha256"],
        "serial variation material pin")
    return chain,report,boundary,materials


def _observe(rows,owner):
    """Only distinct actual verified natural pairs; no ranking by task or reward."""
    seen=set();proof=[]
    for rr,pin in rows:
        sig=_signature(rr["payload"])
        if sig is None or sig in seen or not rr["verified"]:continue
        pairs=[a for a in rr["serial_causal"]["attempts"] if len(a["members"])==2 and owner in a["members"]
            and a["assessment"]["verified"]]
        if not pairs:continue
        seen.add(sig)
        proof.append({"episode":rr["episode"],"receipt_sha256":pin,"structure":sig,
            "verified_pair_workspaces":[a["workspace_sha256"] for a in pairs]})
    return proof


def plan_variation(host,session,checkpoint,*,authorization_sha256,seed,max_births=1):
    """Autonomous request enumeration from existing experience, no task input."""
    require(type(seed) is int and 0<=seed<2**63 and type(max_births) is int and 0<=max_births<=MAX_BIRTHS,
        "serial variation host birth bound")
    chain,report,boundary,materials=_context(host,session,checkpoint,authorization_sha256)
    db=host.db;start=report["source"]["episodes"]
    eps=db.execute("SELECT episode FROM social_episodes_v1 WHERE session=? ORDER BY rowid DESC LIMIT ?",
        (session,min(WINDOW,boundary["episodes"]-start))).fetchall()
    rows=[_episode(db,session,ep,chain[-1][0]) for ep, in reversed(eps)]
    requests=[]
    for parent in materials:
        # Only the existing graph full-material operator is available.
        if parent["kind"]!="graph":continue
        proof=_observe(rows,parent["id"])
        if len(proof)<MIN_EXPERIENCE:continue
        req={"mode":"full-graph-mutation","parent":parent,"experience":proof,"seed":_seed(seed,parent["id"]),
            "required_candidate_bytes":parent["bytes"],"status":STATUS}
        req["id"]="svar-"+_hash([checkpoint,authorization_sha256,req])[:40]
        requests.append(req)
    chosen=[q["id"] for q in sorted(requests,key=lambda q:_hash([seed,q["id"]]))[:max_births]]
    require(_context(host,session,checkpoint,authorization_sha256)[2]==boundary,"serial variation source changed")
    return {"contract":CONTRACT,"session":session,"checkpoint":checkpoint,"authorization_sha256":authorization_sha256,
        "source":boundary,"seed":seed,"max_births":max_births,"requests":requests,"chosen":chosen,
        "scope":"one supported local graph variation operator; no gap detection or admission"}


def _stage_tensor_set(parent,shapes,seed,rate,zero):
    tensors={};metrics={}
    require(set(parent)==set(shapes),"serial variation full parent tensor coverage")
    for k,v in sorted(parent.items()):
        require(tuple(v.shape)==shapes[k] and v.dtype==torch.float32 and v.device.type=="cpu",
            "serial variation parent tensor contract")
        tensors[k],metrics[k]=mutate_tensor(v,seed=_seed(seed,k),rate=rate,zero_scale=zero)
    return tensors,metrics


def stage_variation(host,plan,request_id,output,*,material_root,source_weight_cap,candidate_weight_cap):
    """Stage selected mutation and exact-clone control, no live population edit."""
    require(type(plan) is dict and plan.get("contract")==CONTRACT,"serial variation plan")
    actual=plan_variation(host,plan["session"],plan["checkpoint"],authorization_sha256=plan["authorization_sha256"],
        seed=plan["seed"],max_births=plan["max_births"])
    require(actual==plan and request_id in actual["chosen"],"serial variation stale or unchosen request")
    req=next(q for q in actual["requests"] if q["id"]==request_id)
    _,_,boundary,materials=_context(host,plan["session"],plan["checkpoint"],plan["authorization_sha256"])
    row=req["parent"];root=_root(material_root)
    require(2*row["bytes"]<=_weight_cap(candidate_weight_cap),"serial variation candidate byte cap")
    _material_preflight(root,materials,source_weight_cap)
    out=Path(output).absolute();require(not out.exists() and not out.is_symlink(),"serial variation output exists")
    p=_path(root,row["root"]);raw=json.loads((p/"manifest.json").read_text());m=raw["manifest"]
    shapes,size=architecture(m["contract"]);require(size==row["bytes"],"serial variation architecture bytes")
    parentfile=p/"weights.safetensors";parentpin=digest(parentfile)
    parent=load_file(str(parentfile),device="cpu");zero=rms(parent["message.w"]) or 1.
    out.parent.mkdir(parents=True,exist_ok=True)
    temp=Path(tempfile.mkdtemp(prefix=".serial-variation-",dir=out.parent));results={}
    try:
        for mode,rate in (("clone",0.),("mutation",RATE)):
            dst=temp/mode;dst.mkdir();t,metrics=_stage_tensor_set(parent,shapes,req["seed"],rate,zero)
            w=dst/"weights.safetensors";save_file(t,str(w))
            require(size<=w.stat().st_size<=MAX_FILE,"serial variation file bound")
            reloaded=load_file(str(w),device="cpu")
            require(set(reloaded)==set(parent) and all(torch.equal(v,reloaded[k])
                and v.data_ptr()!=parent[k].data_ptr() and reloaded[k].data_ptr()!=parent[k].data_ptr()
                for k,v in t.items()),"serial variation independent tensor readback")
            require(all(torch.equal(v,parent[k]) for k,v in t.items()) if mode=="clone"
                else all(not torch.equal(v,parent[k]) for k,v in t.items()),"serial variation exact clone/mutation")
            manifest={"contract":MATERIAL,"id":request_id+"-"+mode,"status":STATUS,"mode":mode,
                "parent":row,"parent_weights_sha256":parentpin,"request_sha256":_hash(req),"source_checkpoint":plan["checkpoint"],
                "architecture":m["contract"],"count":row["count"],"seed":req["seed"],"rate":rate,"zero_scale":zero,
                "weight_bytes":size,"weights_sha256":digest(w),"file_bytes":w.stat().st_size,
                "shapes":{k:list(v) for k,v in shapes.items()},"metrics":metrics,"torch_version":str(torch.__version__)}
            pin=_hash(manifest);_write(dst/"manifest.json",{"manifest":manifest,"sha256":pin})
            results[mode]={"manifest_sha256":pin,"weights_sha256":manifest["weights_sha256"],
                "weight_bytes":size,"changed_elements":sum(v["changed"] for v in metrics.values())}
            del t,reloaded
        require(digest(parentfile)==parentpin and _context(host,plan["session"],plan["checkpoint"],
            plan["authorization_sha256"])[2]==boundary,"serial variation source changed")
        report={"contract":CONTRACT,"request_id":request_id,"plan_sha256":_hash(plan),"parent":row["id"],
            "material":results,"candidate_owned_bytes":2*size,"admitted":False,"competence_claim":False}
        _write(temp/"report.json",report);require(not out.exists(),"serial variation output exists")
        temp.rename(out);return report
    finally:
        if temp.exists():shutil.rmtree(temp)
