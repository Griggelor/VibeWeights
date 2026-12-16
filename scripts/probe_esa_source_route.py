"""Prospective paired diagnostic for an original constructed source, not a regrade.
Requires independently pinned original ZIP. No pooling and no production admission.
"""
import argparse
from pathlib import Path
import torch
from safetensors.torch import load
from vibeweights.esa_public_cohort import PARENT,TASKS,manifest,qualify
from vibeweights.esa_rounding import digest
from vibeweights.dialogue_learning import require
from audit_esa_native_sources import read_original,checked_zip
from probe_esa_native_source import setup,source,bits,evaluate_rows,dump,license_copy
from probe_native_bootstrap_comparison import model_hash,tensor_hash

def run(task,path,expected,output):
    output.mkdir(parents=True,exist_ok=False)
    rec,fs,original=read_original(task,path,expected)
    if fs is None:
        dump(output/"report.json",dict(status="NO_CONSTRUCTED_SOURCE",original=rec,
                                       original_gate_unchanged=True,admission=False));return
    m,t,info,name,module=source(expected=original["source"])
    license_copy(output,info)
    base=module.weight.detach().clone()
    require(digest(bits(base))==rec["parent_material_sha256"],"exact source projection material")
    a,b=(torch.from_numpy(fs[k]).contiguous() for k in ("left","right"))
    child=load(checked_zip(path,expected)["child.safetensors"])["weight"]
    rebuilt=(base.float()+a@b.T).to(base.dtype).contiguous()
    require(tensor_hash(rebuilt)==rec["native_child_tensor_sha256"] and tensor_hash(child)==tensor_hash(rebuilt),
            "exact independent native child from original saved factors")
    rows=manifest(task)["payload"]["held"]
    parent=evaluate_rows(m,t,info,rows)
    require(parent==original["arms"]["parent"],"original native parent held receipt replay")
    try:
        with torch.no_grad():module.weight.copy_(rebuilt)
        require(model_hash(m)==rec["native_child_state_sha256"],"exact original reconstructed child state")
        merged=evaluate_rows(m,t,info,rows)
        require(merged==original["arms"]["child"],"original merged held receipt replay")
    finally:
        with torch.no_grad():module.weight.copy_(base)
    h=module.register_forward_hook(lambda _m,args,y:(y.float()+(args[0].float()@b)@a.T).to(y.dtype))
    try:direct=evaluate_rows(m,t,info,rows)
    finally:h.remove()
    require(model_hash(m)==PARENT,"unchanged native parent")
    require([x["answer"]["prefix_sha256"] for x in direct]==[x["answer"]["prefix_sha256"] for x in parent],
            "matched diagnostic prompts")
    dump(output/"report.json",dict(status="COMPLETED",original=rec,source=info,
        arms=dict(parent=parent,merged=merged,factor=direct),original_source_gate=original["source_gate"],
        direct_route_diagnostic=qualify(rows,parent,direct),original_gate_unchanged=True,
        reused_original_held_for_paired_diagnostic=True,new_held_generalization=False,
        no_pooling=True,native_calls=27,admission=False))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--task",choices=TASKS,required=True);p.add_argument("--zip",type=Path,required=True)
    p.add_argument("--sha256",required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();setup();run(a.task,a.zip,a.sha256,a.output)
