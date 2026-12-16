"""Rank-four contrast-first basis from actual practice-only activations."""
import torch
from .dialogue_learning import require
from .native_semantic_offspring import RANK
from .native_aligned_offspring import basis,assert_source
from .native_full_material import tensor_sha

def contrast_basis(cache,scopes):
    assert_source(cache)
    require(type(scopes) is tuple and len(scopes)==2 and len(set(scopes))==2
        and len(cache.rows)==len(cache.examples)==9 and RANK==4,'fixed contextual practice basis')
    names=[e['lesson_id'] for e in cache.examples]
    wanted=['conditional-'+s+'-'+p for s in scopes for p in ('ribbed','dotted')]
    require(names[3:7]==wanted and len(set(names))==9,'exact opposed practice pairs')
    vectors=[];raw=[];records=[]
    def add(v,*,required):
        v=v.detach().double().clone();initial=float(v.norm())
        require(bool(torch.isfinite(v).all()) and initial>0,'finite nonzero actual contrast direction')
        for _ in range(2):
            for q in vectors:v-=float(v@q)*q
        n=float(v.norm())
        if n<=initial*1e-8:
            require(not required,'degenerate opposed practice contrast')
            return False
        v/=n
        j=int(v.abs().argmax())
        if float(v[j])<0:v.neg_()
        vectors.append(v);return True
    for i,scope in enumerate(scopes):
        a,b=cache.rows[3+2*i:5+2*i]
        # Last prompt position predicts the first answer token, before any
        # teacher-forced target token can enter the captured activation.
        x=a['projection_input'][0,-len(a['targets'])].double()
        y=b['projection_input'][0,-len(b['targets'])].double()
        v=x-y;add(v,required=True);raw.append(v)
        records.append(dict(scope=scope,practice_pair=wanted[2*i:2*i+2],
            first_target_activation_sha256=[tensor_sha(x),tensor_sha(y)],
            difference_norm=float(v.norm()),cosine=float(torch.nn.functional.cosine_similarity(x,y,dim=0))))
    aligned=basis(cache,'aligned')
    for v in aligned:
        if len(vectors)==RANK:break
        add(v,required=False)
    require(len(vectors)==RANK,'four independent practice basis directions')
    result=torch.stack(vectors).float().contiguous()
    result=result/result.norm()
    require(result.shape==aligned.shape and bool(torch.isfinite(result).all())
        and abs(float(result.norm())-1)<1e-6,'same fixed rank-four normalized basis')
    def captured(a,v):
        q=a.double()/a.double().norm(dim=1,keepdim=True)
        return float((q@v).square().sum()/v.square().sum())
    for row,v in zip(records,raw,strict=True):
        row.update(aligned_capture=captured(aligned,v),contrast_capture=captured(result,v))
    assert_source(cache)
    return aligned,result,dict(contract='practice-context-contrast-basis-v1',
        rank=RANK,required_contrast_directions=2,remaining_aligned_directions=2,
        first_answer_position_only=True,held_activation_used=False,
        aligned_sha256=tensor_sha(aligned),contrast_sha256=tensor_sha(result),pairs=records)
