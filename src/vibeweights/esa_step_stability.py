"""Practice-only step diagnostics. No checkpoint selection or new qualification."""
import math
import torch

LRS=(.02,.005,.00125,.0003125)

def trajectory_summary(c):
    values=c["trajectory_objective"];base=c["baseline_objective"];final=c["hook_final_objective"]
    if len(values)!=c["steps"] or not values or values[0]!=base or c["zero_objective"]!=base or any(not math.isfinite(x) or x<0 for x in [*values,final]) or base<=0:
        raise ValueError("exact finite objective trajectory")
    seq=[*values,final]
    return dict(baseline=base,after_first_step=seq[1],final=final,first_ratio=seq[1]/base,
                max_ratio=max(seq)/base,final_ratio=final/base,increases=sum(b>a for a,b in zip(seq,seq[1:])),
                decreases=sum(b<a for a,b in zip(seq,seq[1:])),objective_values=seq,
                stepwise_gradient_and_strata_archived=False)

def first_step(gradient,lr,limit):
    if lr not in LRS or not math.isfinite(limit) or limit<=0 or gradient.dtype!=torch.float32 or not bool(torch.isfinite(gradient).all()):
        raise ValueError("fixed finite step inputs")
    b=torch.zeros_like(gradient,requires_grad=True)
    opt=torch.optim.Adam([b],lr=lr)
    b.grad=gradient.detach().clone()
    opt.step()
    with torch.no_grad():
        raw=float(b.norm());clip=raw>limit
        if clip:b.mul_(limit/raw)
    return b.detach(),dict(unclipped_left_norm=raw,left_norm=float(b.norm()),cap_clipped=clip)

def stratum_losses(logits,targets,groups):
    if len(logits)!=len(targets) or len(targets)!=len(groups):raise ValueError("matched groups")
    rows={}
    for v,t,k in zip(logits,targets,groups,strict=True):
        if v.ndim!=2 or len(v)!=len(t) or not len(t):raise ValueError("matched sequence")
        terms=torch.nn.functional.cross_entropy(v.float(),t,reduction="none")
        rows.setdefault(k,[]).append((float(terms.mean()),float(terms[-1]),len(t)))
    return {k:dict(rows=len(v),tokens=sum(x[2] for x in v),mean_sequence_ce=sum(x[0] for x in v)/len(v),mean_last_target_ce=sum(x[1] for x in v)/len(v)) for k,v in sorted(rows.items())}
