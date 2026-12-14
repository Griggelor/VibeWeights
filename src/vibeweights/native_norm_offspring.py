"""Bounded actual native learning in an independently instantiated child.
Only final norm scale can change; objective is full native vocabulary CE.
No parent weight write, retrieval, teacher at evaluation, or admission.
"""
import math
import torch
from .dialogue_learning import require
from .native_semantic_offspring import actual_ce
from .native_full_material import tensor_sha,state_sha
STEPS=2
CAP=.05
STEP_REL=.02

def learn_norm(child,examples):
    require(not child.training and all(p.device.type=='cpu' and not p.requires_grad for p in child.parameters())
            and 1<=len(examples)<=4,'independent frozen CPU native child required')
    w=child.model.norm.weight
    names=[n for n,p in child.named_parameters() if p is w]
    require(len(names)==1 and w.ndim==1 and w.dtype in (torch.float32,torch.bfloat16)
            and bool(torch.isfinite(w).all()),'exact final native scale parameter')
    name=names[0];before={k:tensor_sha(v) for k,v in child.state_dict().items()};parent=state_sha(child)
    original=w.detach().float().clone();size=float(original.norm())
    require(math.isfinite(size) and size>0,'nondegenerate native norm scale')
    trajectory=[]
    w.requires_grad_(True)
    try:
        for i in range(STEPS):
            ce=actual_ce(child,examples)
            g=torch.autograd.grad(ce,w)[0].float()
            loss=float(ce.detach());gn=float(g.norm())
            require(math.isfinite(loss) and math.isfinite(gn) and gn>0,'finite nonzero actual native gradient')
            with torch.no_grad():
                proposed=w.float()-STEP_REL*size*g/gn
                delta=proposed-original
                if float(delta.norm())>.99*CAP*size:
                    proposed=original+delta*(.99*CAP*size/float(delta.norm()))
                rounded=proposed.to(w.dtype)
                relative=float((rounded.float()-original).norm())/size
                require(0<relative<=CAP and bool(torch.isfinite(rounded).all()) and not torch.equal(w,rounded),
                        'nonzero bounded actual rounded norm update')
                w.copy_(rounded)
            trajectory.append(dict(step=i+1,native_ce_before=loss,gradient_norm=gn,realized_relative_change=relative))
    finally:w.requires_grad_(False)
    with torch.no_grad():merged=float(actual_ce(child,examples))
    after={k:tensor_sha(v) for k,v in child.state_dict().items()}
    require(math.isfinite(merged) and set(before)==set(after)
            and [k for k in before if before[k]!=after[k]]==[name] and state_sha(child)!=parent,
            'exact single changed native tensor')
    return dict(contract='native-final-norm-offspring-v1',parent_state_sha256=parent,
        state_sha256=state_sha(child),parameter=name,original_tensor_sha256=before[name],tensor_sha256=after[name],
        changed_tensor_count=1,unchanged_tensor_count=len(before)-1,steps=STEPS,relative_cap=CAP,
        step_relative=STEP_REL,trajectory=trajectory,merged_native_ce=merged,
        target_token_exposures=STEPS*sum(len(e['target_ids']) for e in examples),
        input_token_exposures=STEPS*sum(e['input_ids'].numel() for e in examples),admission=False)
