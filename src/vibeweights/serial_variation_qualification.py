"""Isolated native qualification of actual serial graph variations.

All available receivers are exercised equally, not routed by expected answer.
The reference runtime's exact four-owner topology is NOT modified. Material
identity/coverage is checked before use. Negative outcomes are first-class.
"""
import json
from pathlib import Path
import torch
from safetensors.torch import load_file
from .abi import ContractError
from .qwen3_fragments import _hash
from .factory import digest
from .native_material_registry import _root,_path
from .managed_serial_application import _weight_cap,_construct,_release,_resident
from .serial_reactivation_restore import _material_preflight
from .serial_local_variation import (plan_variation,_context,_stage_tensor_set,MATERIAL,STATUS)
from .graph_full_reproduction import architecture,MAX_FILE,DIRECT,TRAINED
from .full_expert_mutation import rms,RATE
from .reachability_weights import ReachabilityWeights,encode_input
from .reachability_learned_gates import LearnedReachability
from .reachability_protocol import decode,bfs_distances
from .social_serial_context import native_payload
from .managed_serial_retention import _signature
from .social_serial import require

CONTRACT="serial-variation-native-qualification-v1"
ARMS=("parent","clone","mutation")
MAX_CASES=128


def read_candidate(path,req,plan,pin,mode,parent,architecture_kind,parent_file_pin):
    """Cold verify full staged tensor material and exact deterministic operator."""
    p=_root(path);mf=_path(p,"manifest.json");w=_path(p,"weights.safetensors")
    require(mf.stat().st_size<=32768 and w.stat().st_size<=MAX_FILE,"variation qualification material bound")
    raw=json.loads(mf.read_text());m=raw["manifest"]
    shapes,size=architecture(architecture_kind);rate=0. if mode=="clone" else RATE
    zero=rms(parent["message.w"]) or 1.
    expected={"contract":MATERIAL,"id":req["id"]+"-"+mode,"status":STATUS,"mode":mode,
        "parent":req["parent"],"parent_weights_sha256":parent_file_pin,"request_sha256":_hash(req),
        "source_checkpoint":plan["checkpoint"],"architecture":architecture_kind,"count":req["parent"]["count"],
        "seed":req["seed"],"rate":rate,"zero_scale":zero,"weight_bytes":size,
        "shapes":{k:list(v) for k,v in shapes.items()},"torch_version":str(torch.__version__)}
    require(set(raw)=={"manifest","sha256"} and raw["sha256"]==pin==_hash(m)
        and set(m)==set(expected)|{"metrics","weights_sha256","file_bytes"}
        and all(m[k]==v for k,v in expected.items()) and w.stat().st_size==m["file_bytes"]
        and size<=m["file_bytes"] and digest(w)==m["weights_sha256"],
        "variation qualification candidate pin/provenance")
    tensors=load_file(str(w),device="cpu")
    want,metrics=_stage_tensor_set(parent,shapes,req["seed"],rate,zero)
    require(set(tensors)==set(want) and all(tensors[k].dtype==torch.float32 and torch.equal(tensors[k],v)
        and tensors[k].data_ptr()!=parent[k].data_ptr() for k,v in want.items())
        and m["metrics"]==metrics and digest(w)==m["weights_sha256"],"variation qualification actual mutation")
    return tensors,m


def _truth(raw):
    n,e,s,_=decode(raw);b=set(bfs_distances(n,e,s))
    closure={s}
    for _ in range(n):
        nxt=closure|{v for u,v in e if u in closure}
        if nxt==closure:break
        closure=nxt
    require(b==closure,"variation qualification independent graph agreement")
    return [int(i in b) for i in range(n)]


class _FrozenKernel:
    def __init__(self,tensors,kind):
        self.t=tensors;self.kind=kind
    def forward(self,x):
        cls=ReachabilityWeights if self.kind==DIRECT else LearnedReachability
        return cls.forward(self,x,return_state=True)


def summarize(records,receiver_ids):
    """Separate measurement completion from competence/admission decision."""
    out={}
    for arm in ARMS:
        a={"supported":0,"unsupported":0,"exact_state":0,"receiver_correct":dict.fromkeys(receiver_ids,0),
            "native_forwards":0,"bridge_calls":0,"families":{}}
        for rec in records:
            row=rec["arms"][arm]
            a["native_forwards"]+=row["native_forwards"];a["bridge_calls"]+=row["bridge_calls"]
            f=a["families"].setdefault(rec["family"],{"supported":0,"exact_state":0,"receiver_correct":dict.fromkeys(receiver_ids,0)})
            if rec["expected_state"] is None:
                a["unsupported"]+=1
                continue
            a["supported"]+=1;f["supported"]+=1
            exact=row["state"]==rec["expected_state"];a["exact_state"]+=exact;f["exact_state"]+=exact
            for k in receiver_ids:
                ok=row["outputs"][k]==rec["expected_outputs"][k]
                a["receiver_correct"][k]+=ok;f["receiver_correct"][k]+=ok
        out[arm]=a
    parent,clone,mut=(out[k] for k in ARMS)
    same=all(x["arms"]["parent"]==x["arms"]["clone"] for x in records)
    retained=all(mut["families"][k]["exact_state"]>=f["exact_state"] and
        all(mut["families"][k]["receiver_correct"][o]>=f["receiver_correct"][o] for o in receiver_ids)
        for k,f in parent["families"].items())
    gained=sum(any(x["arms"]["parent"]["outputs"][k]!=x["expected_outputs"][k]
        and x["arms"]["mutation"]["outputs"][k]==x["expected_outputs"][k] for k in receiver_ids)
        for x in records if x["expected_state"] is not None)
    return {"arms":out,"clone_reproduced":same,"mutation_retains_all_families":retained,
        "cases_with_receiver_gain":gained,"new_competence_claim":False,"admitted":False,
        "disposition":"RETAIN_EXPERIMENTAL" if retained else "REJECT_RETENTION_LOSS"}


@torch.inference_mode(False)
@torch.no_grad()
def qualify_variation(host,plan,material_root,candidate_root,pins,cases,*,weight_budget_bytes,forward_budget):
    actual=plan_variation(host,plan["session"],plan["checkpoint"],authorization_sha256=plan["authorization_sha256"],
        seed=plan["seed"],max_births=plan["max_births"])
    require(actual==plan and len(plan["chosen"])==1,"variation qualification exact plan")
    req=next(q for q in plan["requests"] if q["id"]==plan["chosen"][0]);row=req["parent"]
    chain,report,boundary,materials=_context(host,plan["session"],plan["checkpoint"],plan["authorization_sha256"])
    root=_root(material_root);croot=_root(candidate_root)
    full=sum(r["bytes"] for r in materials)
    require(full+row["bytes"]<=_weight_cap(weight_budget_bytes),"variation qualification resident cap")
    require(type(cases) in (tuple,list) and 8<=len(cases)<=MAX_CASES,"variation qualification cohort bound")
    # Reject repeats against the entire actual source and qualification cohorts.
    seen=set()
    for raw, in host.db.execute("SELECT receipt FROM social_episodes_v1 WHERE session=?",(plan["session"],)):
        sig=_signature(json.loads(raw)["payload"])
        if sig is not None:seen.add(sig)
    supported=0;payloads=set();records=[]
    for case in cases:
        require(type(case) is dict and set(case)=={"family","payload"},"variation qualification case schema")
        payload=case["payload"];raw=native_payload(payload);sig=_signature(payload);ph=_hash(payload)
        require(ph not in payloads and (sig is None or sig not in seen),"variation qualification cohort overlap")
        payloads.add(ph)
        if sig is not None:seen.add(sig);supported+=1
        records.append({"family":case["family"],"payload_sha256":ph,"expected_state":None if raw is None else _truth(raw),
            "expected_outputs":{},"arms":{}})
    require(supported>=8 and type(forward_budget) is int and 3*supported*4<=forward_budget<=2**20,
        "variation qualification forward cap")
    _material_preflight(root,materials,full)
    require(set(pins)=={"clone","mutation"},"variation qualification exact candidate pins")
    peers=[]
    try:
        peers=_construct(root,materials,full,receiver_count=3)
        graph=next(p for p in peers if p.id==row["id"]);receivers={p.id:p for p in peers if p.id!=row["id"]}
        parent=graph.core._kernel.t;kind=graph.core.kind
        require(kind in (DIRECT,TRAINED) and sum(_resident(p) for p in peers)==full,"variation qualification exact parent")
        parent_pin=digest(_path(root,row["root"])/"weights.safetensors")
        for rec in records:
            truth=rec["expected_state"]
            if truth is not None:
                for k,p in receivers.items():
                    count=sum(truth) if p.bridge.m["mode"]=="paired" else len(truth)-sum(truth)
                    rec["expected_outputs"][k]=float(2*(count%2)-1)
        for arm in ARMS:
            if arm=="parent":kernel=_FrozenKernel(parent,kind)
            else:
                tensors,manifest=read_candidate(_path(croot,arm),req,plan,pins[arm],arm,parent,kind,parent_pin)
                require(sum(v.numel()*v.element_size() for v in tensors.values())==row["bytes"],"variation qualification candidate bytes")
                kernel=_FrozenKernel(tensors,kind)
            for rec,case in zip(records,cases):
                raw=native_payload(case["payload"])
                if raw is None:
                    rec["arms"][arm]={"state":None,"outputs":{},"native_forwards":0,"bridge_calls":0}
                    continue
                n=decode(raw)[0]
                state=kernel.forward(encode_input(raw)[None,:])[0,:n]
                outputs={}
                for k,p in receivers.items():
                    result=p.receiver.forward_embeddings(p.bridge.forward(state),
                        cache_budget_bytes=p.receiver.cache_payload_bytes(n+1,n))
                    require(result["id"] in (0,1) and result["tokens"]==n+1 and result["loops"]==n,
                        "variation qualification actual receiver recurrence")
                    outputs[k]=float(2*result["id"]-1)
                rec["arms"][arm]={"state":state.tolist(),"outputs":outputs,"native_forwards":4,"bridge_calls":3}
            del kernel
            if arm!="parent":del tensors
        require(digest(_path(root,row["root"])/"weights.safetensors")==parent_pin and
            _context(host,plan["session"],plan["checkpoint"],plan["authorization_sha256"])[2]==boundary,
            "variation qualification source unchanged")
        result=summarize(records,sorted(receivers))
        require(sum(x["native_forwards"] for x in result["arms"].values())<=forward_budget,
            "variation qualification actual forward cap")
        return {"contract":CONTRACT,"checkpoint":plan["checkpoint"],"plan_sha256":_hash(plan),"candidate_pins":pins,
            "dataset_sha256":_hash(cases),"records_sha256":_hash(records),"resident_cap":weight_budget_bytes,
            "forward_budget":forward_budget,**result},records
    finally:_release(peers)
