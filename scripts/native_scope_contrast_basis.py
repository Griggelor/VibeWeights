"""Prospective third scope direction; unchanged rank-four control."""
import torch
from vibeweights.dialogue_learning import require
from vibeweights.native_aligned_offspring import assert_source
from vibeweights.native_full_material import tensor_sha

def scope_basis(cache,control):
    assert_source(cache)
    require(len(cache.rows)==len(cache.examples)==2 and [x['lesson_id'] for x in cache.examples]==['scope-pair-same','scope-pair-other']
        and control.ndim==2 and control.shape[0]==4 and control.dtype==torch.float32
        and abs(float(control.norm())-1)<1e-6,'fixed paired scope practice and control basis')
    a,b=cache.rows
    x=a['projection_input'][0,-len(a['targets'])].double().contiguous()
    y=b['projection_input'][0,-len(b['targets'])].double().contiguous()
    require(x.shape==y.shape==control.shape[1:],'exact practice activation width')
    v=x-y;vectors=[]
    def add(t,required):
        t=t.double().clone();initial=float(t.norm())
        require(bool(torch.isfinite(t).all()) and initial>0,'finite scope basis direction')
        for _ in range(2):
            for q in vectors:t-=float(t@q)*q
        n=float(t.norm())
        if n<=initial*1e-8:
            require(not required,'degenerate independent scope direction')
            return
        t/=n
        if float(t[int(t.abs().argmax())])<0:t.neg_()
        vectors.append(t)
    for t in control[:2]:add(t,True)
    add(v,True)
    for t in control[2:]:
        if len(vectors)==4:break
        add(t,False)
    require(len(vectors)==4,'fixed rank-four scope contrast basis')
    result=torch.stack(vectors).float().contiguous();result/=result.norm()
    def capture(a):
        q=a.double()/a.double().norm(dim=1,keepdim=True)
        return float((q@v).square().sum()/v.square().sum())
    geometry=dict(contract='scope-contrast-basis-v1',rank=4,first_answer_position_only=True,
        held_activation_used=False,scope_activation_sha256=[tensor_sha(x),tensor_sha(y)],
        control_sha256=tensor_sha(control),candidate_sha256=tensor_sha(result),
        scope_difference_norm=float(v.norm()),scope_control_capture=capture(control),scope_candidate_capture=capture(result))
    assert_source(cache)
    return result,geometry,{'scope-same':x,'scope-other':y}
