"""Original objective material readback, fixed fresh one-step practice-only probes."""
import argparse,json,math
from pathlib import Path
import torch
from vibeweights.esa_step_stability import LRS,trajectory_summary,first_step,stratum_losses
from vibeweights.esa_matched_scope_cohort import manifest,SPECS,PARENT,pin,qualify
from vibeweights.native_target_tail_replay import TargetTailReplay
from vibeweights.native_aligned_offspring import basis,assert_source,CAP
from vibeweights.native_semantic_offspring import frob
from vibeweights.native_full_material import tensor_sha
from vibeweights.dialogue_learning import require
from audit_esa_matched_scope_sources import checked_zip,sha,_validate_rows
from probe_esa_matched_scope_source import setup,source,practice_examples,dump,read,license_copy
from cohort_retention_rehearsal_semantic import examples as anchor_examples
from probe_native_bootstrap_comparison import model_hash,tensor_hash
from esa_fit_lifecycle import components

PINS={
"capsule":("2fdbf2b41ab606c33a5d0cdf72a0612ee5a70150524721c1e2e0d5e018eb3981","a52ee1b91f9c11830f11b2433d03e740d9d0cd90764eb6bc35dd2c5be763a77e"),
"lantern":("eb490ea47e7c0bea6ee32e593666d72f7cc6244fde51e521d5ab82b09e7763e0","65c6290dda346c6406cf6b6255c1d3988d3f737355b1153f2483aeb3f092a988")}
def original(task,path,digest):
    from safetensors.torch import load
    data=checked_zip(path,digest);r=json.loads(data["report.json"]);c=json.loads(data["cold.json"])
    require(r["task"]==task and r["status"]=="SOURCE_NOT_QUALIFIED" and not r["source_qualified"] and not r["esa2b_pooling_eligible"] and r["source"]["state_sha256"]==PARENT and c["report_sha256"]==sha(data["report.json"]) and c["status"]=="COLD_EXACT","exact negative original objective source")
    require(json.loads(data["manifest.json"])==manifest(task) and pin(r["objective_material"])==r["objective_material_sha256"],"exact objective material")
    p=manifest(task)["payload"]
    for arm in ("parent","child"):_validate_rows(p["held"],r["arms"][arm])
    require(qualify(p["held"],r["arms"]["parent"],r["arms"]["child"])==r["source_gate"],"unchanged original gate")
    f=load(data["factors.safetensors"]);w=load(data["child.safetensors"])
    require(sha(data["factors.safetensors"])==r["factor_file_sha256"] and {k:tensor_hash(v) for k,v in f.items()}==r["factor_tensor_sha256"] and tensor_hash(w["weight"])==r["construction"]["weight_tensor_sha256"],"exact original material")
    require(sha(data["child.safetensors"])==r["construction"]["weight_file_sha256"],"exact original child bytes")
    return r,f,json.loads(data["anchors.json"])

def run(task,first,repeat):
    r,f,anchor=original(task,first,PINS[task][0]);q,g,_=original(task,repeat,PINS[task][1])
    c=r["construction"];d=q["construction"]
    require(r["practice_token_sha256"]==q["practice_token_sha256"] and r["objective_material"]==q["objective_material"] and c["cache_sha256"]==d["cache_sha256"] and torch.equal(f["right"],g["right"]),"matched original practice inputs")
    if task=="capsule":
        from vibeweights.esa_first_answer_objective import objective,objective_specs
    else:
        from vibeweights.esa_balanced_sequence_objective import objective,objective_specs
    m,t,info,name,module=source(expected=r["source"])
    p=manifest(task)["payload"];ex=practice_examples(t,info,p)+anchor_examples(t,info,anchor,PARENT)
    require(pin([{k:tensor_hash(e[k]) for k in ("input_ids","target_ids")} for e in ex])==r["practice_token_sha256"],"exact original practice tokens")
    cache=TargetTailReplay(m,ex);assert_source(cache);a=f["right"].T.contiguous()
    require(cache.cache_sha==c["cache_sha256"] and torch.equal(a,basis(cache,"aligned")) and tensor_sha(a)==c["probe"]["basis_sha256"],"exact original practice cache and basis")
    material=r["objective_material"];s=SPECS[task]
    groups=[("known" if v["expected"]==s["value"] else "opposite" if v["expected"]==s["opposite"] else "unknown") for v in p["practice"]]+["rehearsal"]*4
    b=torch.zeros_like(f["left"],requires_grad=True)
    h=module.register_forward_hook(lambda _m,args,y:(y.float()+(args[0].float()@a.T)@b.T).to(y.dtype))
    def eval_terms(native=False):
        vals,logits=components(cache,material,objective,objective_specs,native=native)
        return vals,logits
    def readout(vals,logits):
        return dict(objective=float(vals[0]),full_ce=float(vals[1]),component=float(vals[2]),
            logits_sha256=[tensor_hash(v) for v in logits],strata=stratum_losses(logits,[row["targets"] for row in cache.rows],groups))
    rows=[]
    try:
        vals,logits=eval_terms()
        baseline=readout(vals,logits)
        gradient=torch.autograd.grad(vals[0],b,retain_graph=True)[0].detach()
        grad_strata={}
        for k in sorted(set(groups)):
            group_loss=sum(torch.nn.functional.cross_entropy(v.float(),row["targets"]) for v,row,j in zip(logits,cache.rows,groups,strict=True) if j==k)/groups.count(k)
            grad_strata[k]=torch.autograd.grad(group_loss,b,retain_graph=True)[0].detach()
        del vals,logits
        require(baseline["objective"]==c["baseline_objective"],"exact original zero objective")
        limit=CAP*frob(module.weight.detach())/frob(a)
        with torch.no_grad():
            native=readout(*eval_terms(native=True))
            require(native==baseline,"exact native zero logits and objective")
            for lr in LRS:
                step,meta=first_step(gradient,lr,limit);b.copy_(step)
                approx=readout(*eval_terms());actual=readout(*eval_terms(native=True))
                rows.append(dict(lr=lr,**meta,cached=approx,native=actual,exact=approx==actual,
                    intended_relative_change=frob(b@a)/frob(module.weight.detach()),step_sha256=tensor_hash(b)))
        dots={k:{j:float(torch.nn.functional.cosine_similarity(v.flatten().double(),w.flatten().double(),dim=0)) for j,w in grad_strata.items()} for k,v in grad_strata.items()}
    finally:h.remove()
    require(model_hash(m)==PARENT,"unchanged parent")
    return dict(contract="esa2m-practice-step-stability-v1",task=task,source=info,original=trajectory_summary(c),repeat=trajectory_summary(d),
        same_final_material=c["weight_tensor_sha256"]==d["weight_tensor_sha256"],same_held_answers=r["arms"]==q["arms"],
        baseline=baseline,gradient_norm=float(gradient.norm()),stratum_gradient_norms={k:float(v.norm()) for k,v in grad_strata.items()},stratum_cosines=dots,rows=rows,
        all_forward_comparisons_exact=all(x["exact"] for x in rows),no_selected_step=True,no_held_forward_or_selection=True,training_steps=0,child_exported=False,admission=False)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--task",choices=PINS,required=True);p.add_argument("--original",type=Path,required=True);p.add_argument("--repeat",type=Path,required=True);p.add_argument("--output",type=Path,required=True);p.add_argument("--cold",action="store_true");a=p.parse_args()
    setup();r=run(a.task,a.original,a.repeat)
    if a.cold:
        require(r==read(a.output/"report.json"),"exact independent cold practice diagnostic")
        dump(a.output/"cold.json",dict(status="COLD_EXACT",report_sha256=sha((a.output/"report.json").read_bytes()),admission=False))
    else:
        a.output.mkdir(parents=True,exist_ok=False);dump(a.output/"report.json",r);license_copy(a.output,r["source"])
