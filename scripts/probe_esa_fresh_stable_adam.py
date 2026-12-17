"""Fresh matched native balanced Adam trajectories, selected on development only."""
import argparse,gc,math
from pathlib import Path
import torch
from safetensors.torch import save_file,load_file
from vibeweights.esa_stable_adam_protocol import protocol,validate,choose,ARMS,TASKS,CONTRACT
from vibeweights.esa_fresh_scope_protocol import SPECS,PARENT,pin,qualify
from vibeweights.esa_balanced_sequence_objective import candidate_specs,objective_specs
from vibeweights.esa_step_stability import stratum_losses
from vibeweights.native_target_tail_replay import TargetTailReplay
from vibeweights.native_aligned_offspring import basis,assert_source,CAP,STEPS
from vibeweights.native_semantic_offspring import frob
from vibeweights.dialogue_learning import require
from probe_esa_balanced_sequence_source import setup,source,practice_examples,evaluate_rows,dump,read,sha,license_copy,bits
from probe_native_bootstrap_comparison import load_candidate,model_hash,tensor_hash
from cohort_retention_rehearsal_semantic import anchors,assess_anchor,anchor_material,examples as anchor_examples
from probe_scoped_causal_learning import generate
from esa_native_fit_balanced_sequence import components,probe_objective
from vibeweights.esa_rounding import audit

def fit(cache,a,material,lr):
    w=cache.module.weight.detach();before=w.clone();size=frob(w)
    b=torch.zeros(w.shape[0],a.shape[0],requires_grad=True);opt=torch.optim.Adam([b],lr=lr)
    limit=CAP*size/frob(a);trace=[]
    h=cache.module.register_forward_hook(lambda _m,args,y:(y.float()+(args[0].float()@a.T)@b.T).to(y.dtype))
    def metrics(terms,logits):
        vals=[float(v.detach()) for v in terms]
        require(all(math.isfinite(v) for v in vals),"finite practice objective")
        return dict(objective=vals[0],ce=vals[1],balanced=vals[2],
            strata=stratum_losses([v.detach() for v in logits],[r["targets"] for r in cache.rows],objective_specs(material)))
    try:
        for i in range(STEPS):
            opt.zero_grad(set_to_none=True);terms,logits=components(cache,material);row=metrics(terms,logits)
            terms[0].backward();require(b.grad is not None and bool(torch.isfinite(b.grad).all()),"finite gradient")
            row["gradient_norm"]=float(b.grad.norm());old=b.detach().clone();opt.step()
            with torch.no_grad():
                raw=frob(b)
                if raw>limit:b.mul_(limit/raw)
                row.update(step=i+1,unclipped_left_norm=raw,left_norm=frob(b),cap_clipped=raw>limit,step_norm=frob(b-old))
            trace.append(row)
        with torch.no_grad():final=metrics(*components(cache,material))
    finally:h.remove()
    require(torch.equal(w,before),"unchanged parent")
    left=b.detach().clone().contiguous();right=a.T.contiguous()
    candidate=(w.float()+left@right.T).to(w.dtype).contiguous()
    realized=frob(candidate.float()-w.float())/size
    require(0<realized<=CAP and bool(torch.isfinite(candidate).all()),"bounded nonzero rounded candidate")
    assert_source(cache)
    return candidate,dict(left=left,right=right),dict(trace=trace,final=final,realized_relative_change=realized,
        intended_relative_change=frob(left@right.T)/size,steps=STEPS,lr=lr)

def train(task,out):
    out.mkdir(parents=True,exist_ok=False);p=protocol(task);rows=validate(p,task);dump(out/"protocol.json",p)
    m,t,info,name,module=source();license_copy(out,info)
    r=dict(contract=CONTRACT,task=task,source=info,projection=name,protocol_sha256=pin(p),status="PREFLIGHT",admission=False,pooling=False)
    r["preflight"]=evaluate_rows(m,t,info,rows["preflight"])
    aa=[]
    for q in anchors():
        answer=generate(m,t,info,q["prompt"],limit=32);aa.append(dict(task=q,answer=answer,assessment=assess_anchor(q,answer)))
    r["anchors"]=aa;dump(out/"report.json",r)
    if not all(x["assessment"]["verified"] for x in r["preflight"]+aa):
        r["status"]="PREFLIGHT_REFUSED";dump(out/"report.json",r);return
    ex=practice_examples(t,info,rows)+anchor_examples(t,info,anchor_material(aa,PARENT),PARENT)
    s=SPECS[task];material=candidate_specs(rows["practice"],[s["value"],s["opposite"],"unknown"])
    r["practice_token_sha256"]=pin([{k:tensor_hash(e[k]) for k in ("input_ids","target_ids")} for e in ex])
    r["objective_material"]=material
    cache=TargetTailReplay(m,ex);a=basis(cache,"aligned");receipt=probe_objective(cache,a,material)
    r["probe"]=receipt;r["cache_sha256"]=cache.cache_sha;dump(out/"report.json",r)
    if not receipt["passed"]:
        r["status"]="PROBE_REFUSED";dump(out/"report.json",r);return
    r["arms"]={};r["status"]="FITTING";dump(out/"report.json",r)
    for arm,lr in ARMS.items():
        w,f,rec=fit(cache,a,material,lr);path=out/(arm+".safetensors")
        save_file({"weight":w,**f},str(path))
        rec.update(file_sha256=sha(path),tensor_sha256={k:tensor_hash(v) for k,v in {"weight":w,**f}.items()},
            rounding=audit(bits(module.weight.detach()),f["left"].numpy(),f["right"].numpy(),bits(w)))
        r["arms"][arm]=rec;dump(out/"report.json",r)
    del cache;gc.collect()
    require(model_hash(m)==PARENT,"unchanged native parent")
    r["status"]="CONSTRUCTED";dump(out/"report.json",r)

def evaluate(task,out,cold):
    p=read(out/"protocol.json");rows=validate(p,task);r=read(out/"report.json")
    require(r["protocol_sha256"]==pin(p),"exact grant")
    if r["status"] in ("PREFLIGHT_REFUSED","PROBE_REFUSED"):
        require(not list(out.glob("*.safetensors")),"no refused child")
        if cold:dump(out/"cold.json",dict(status="NO_CHILD_REFUSED",report_sha256=sha(out/"report.json"),admission=False))
        return
    require(r["status"]==("COMPLETED" if cold else "CONSTRUCTED"),"exact phase")
    m,t,info,name,module=source(expected=r["source"]);original=module.weight.detach().clone()
    def apply(arm):
        if arm=="parent":
            with torch.no_grad():module.weight.copy_(original)
            require(model_hash(m)==PARENT,"restored parent");return
        rec=r["arms"][arm];path=out/(arm+".safetensors");v=load_file(str(path))
        require(sha(path)==rec["file_sha256"] and {k:tensor_hash(x) for k,x in v.items()}==rec["tensor_sha256"],"exact saved material")
        require(audit(bits(original),v["left"].numpy(),v["right"].numpy(),bits(v["weight"]))==rec["rounding"],"exact rounding")
        with torch.no_grad():module.weight.copy_(v["weight"])
    dev={}
    for arm in ARMS:
        apply(arm);dev[arm]=evaluate_rows(m,t,info,rows["development"])
    selected=choose(rows["development"],dev)
    if cold:require(dev==r["development"] and selected==r["selected"],"exact development and frozen selection")
    else:
        r.update(development=dev,selected=selected,status="SELECTED_BEFORE_HELD");dump(out/"report.json",r)
    held={}
    for arm in ("parent",selected):
        apply(arm);state=model_hash(m);held[arm]=evaluate_rows(m,t,info,rows["held"]);require(model_hash(m)==state,"frozen held")
    apply("parent");gate=qualify(rows["held"],held["parent"],held[selected])
    if cold:
        require(held==r["held"] and gate==r["source_gate"],"exact cold selected held")
        dump(out/"cold.json",dict(status="COLD_EXACT",report_sha256=sha(out/"report.json"),admission=False))
    else:
        r.update(status="COMPLETED",held=held,source_gate=gate,pooling=False,admission=False);dump(out/"report.json",r)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--phase",choices=("download-model","train","eval","cold"),required=True);p.add_argument("--task",choices=TASKS);p.add_argument("--output",type=Path);a=p.parse_args();setup()
    if a.phase=="download-model":load_candidate("phi")
    elif a.phase=="train":train(a.task,a.output)
    else:evaluate(a.task,a.output,a.phase=="cold")
