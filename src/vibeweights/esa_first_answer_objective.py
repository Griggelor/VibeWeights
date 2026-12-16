"""Explicit first-answer discrimination, while retaining full vocabulary CE.
Prospective separate objective; never qualified by the original CE probe alone.
"""
import torch
import torch.nn.functional as F

CONTRACT="esa2g-first-answer-contrast-v1"
CONTRAST_WEIGHT=.25

def objective(logits,targets,specs):
    """All sequences are actual target-position full-vocabulary logits.
    specs: None for rehearsal or (three distinct token IDs, correct index).
    """
    if not 1<=len(logits)==len(targets)==len(specs)<=16:
        raise ValueError("bounded exact training rows")
    full=[];contrast=[];ntokens=0
    for v,t,s in zip(logits,targets,specs,strict=True):
        if (v.ndim!=2 or t.ndim!=1 or v.shape[0]!=t.numel() or t.numel()==0
                or v.dtype not in (torch.float32,torch.bfloat16)
                or t.dtype!=torch.long or not bool(torch.isfinite(v).all())
                or not bool(((t>=0)&(t<v.shape[1])).all())):
            raise ValueError("finite matched actual target logits")
        full.append(F.cross_entropy(v.float(),t,reduction="sum"))
        ntokens+=t.numel()
        if s is not None:
            ids,correct=s
            if (len(ids)!=3 or len(set(ids))!=3 or any(type(i) is not int or not 0<=i<v.shape[1] for i in ids)
                or type(correct) is not int or not 0<=correct<3 or int(t[0])!=ids[correct]):
                raise ValueError("distinct actual first answer token IDs")
            z=v[0,list(ids)].float().reshape(1,3)
            contrast.append(F.cross_entropy(z,torch.tensor([correct],dtype=torch.long)))
    if not contrast:raise ValueError("explicit practice discrimination required")
    ce=sum(full)/ntokens;first=sum(contrast)/len(contrast)
    return ce+CONTRAST_WEIGHT*first,ce,first

def candidate_specs(tokenizer,rows,values,anchor_count=4):
    if (len(values)!=3 or len(set(values))!=3 or len(rows)!=9
        or anchor_count!=4 or any(r["expected"] not in values for r in rows)):
        raise ValueError("fixed public known/opposite/unknown practice")
    ids=[]
    for v in values:
        tokens=tokenizer.encode(v.capitalize()+".",add_special_tokens=False)
        if not tokens:raise ValueError("nonempty candidate answer tokenization")
        ids.append(int(tokens[0]))
    if len(set(ids))!=3:raise ValueError("first answer token collision")
    return [dict(lesson_id=r["id"],ids=ids.copy(),correct=values.index(r["expected"])) for r in rows]+[None]*anchor_count

def objective_specs(material):
    return [None if s is None else (s["ids"],s["correct"]) for s in material]
