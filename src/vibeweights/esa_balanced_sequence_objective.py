"""Balanced full-sequence likelihood control; no new native qualification implied."""
import torch
import torch.nn.functional as F

CONTRACT="esa2j-balanced-sequence-objective-v1"
BALANCE_WEIGHT=.5
GROUPS=("known","opposite","unknown","rehearsal")

def candidate_specs(rows,values,anchor_count=4):
    if len(rows)!=9 or len(values)!=3 or len(set(values))!=3 or anchor_count!=4:
        raise ValueError("fixed nine public practice plus four rehearsal rows")
    groups={v:k for v,k in zip(values,GROUPS[:3],strict=True)}
    if any(r["expected"] not in groups for r in rows):
        raise ValueError("exact known/opposite/unknown practice labels")
    return [dict(lesson_id=r["id"],group=groups[r["expected"]]) for r in rows]+[None]*anchor_count

def objective_specs(material):
    return ["rehearsal" if s is None else s["group"] for s in material]

def objective(logits,targets,specs):
    if not 1<=len(logits)==len(targets)==len(specs)<=16 or set(specs)!=set(GROUPS):
        raise ValueError("complete four-stratum actual target sequences")
    sums=[];strata={k:[] for k in GROUPS};ntokens=0
    for v,t,s in zip(logits,targets,specs,strict=True):
        if (v.ndim!=2 or t.ndim!=1 or v.shape[0]!=t.numel() or t.numel()==0
                or v.dtype not in (torch.float32,torch.bfloat16)
                or t.dtype!=torch.long or not bool(torch.isfinite(v).all())
                or not bool(((t>=0)&(t<v.shape[1])).all())):
            raise ValueError("finite matched actual target logits")
        loss=F.cross_entropy(v.float(),t,reduction="sum")
        sums.append(loss);ntokens+=t.numel()
        strata[s].append(loss/t.numel())
    ce=sum(sums)/ntokens
    balanced=sum(sum(v)/len(v) for v in strata.values())/len(GROUPS)
    return (1-BALANCE_WEIGHT)*ce+BALANCE_WEIGHT*balanced,ce,balanced
