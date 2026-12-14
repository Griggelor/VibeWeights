"""Training-free nullspace repair of an actual rejected native mutation.

Project the learned delta out of protected parent activation directions.
Compare against an ordinary norm-matched scale control. No model write,
held input, runtime adapter, or competence/promotion claim.
"""
import math
import torch
from .dialogue_learning import require
from .native_full_material import tensor_sha

CONTRACT='native-projection-repair-v1'
MAX_ANCHORS=256
MAX_RELATIVE=.03
MATCH_TOLERANCE=.05
BLOCK=128

def repair(parent,child,protected):
    require(isinstance(parent,torch.Tensor) and isinstance(child,torch.Tensor)
            and parent.ndim==2 and parent.shape==child.shape
            and parent.dtype==child.dtype and parent.dtype in (torch.float32,torch.bfloat16)
            and parent.device.type==child.device.type=='cpu'
            and not parent.requires_grad and not child.requires_grad
            and bool(torch.isfinite(parent).all()) and bool(torch.isfinite(child).all()),
            'actual frozen native weight ABI')
    require(isinstance(protected,torch.Tensor) and protected.ndim==2
            and 1<=len(protected)<=MAX_ANCHORS and len(protected)<parent.shape[1]==protected.shape[1]
            and protected.device.type=='cpu' and not protected.requires_grad
            and bool(torch.isfinite(protected).all()),'bounded finite protected parent activation span')
    with torch.no_grad():
        p=protected.double();pn=float(p.norm())
        require(math.isfinite(pn) and pn>0,'nondegenerate protected rows')
        _,s,v=torch.linalg.svd(p,full_matrices=False)
        rank=int((s>s[0]*1e-8).sum());q=v[:rank].contiguous()
        require(0<rank<parent.shape[1],'nonempty protected span and nullspace')
        projected=torch.empty_like(parent)
        squares={k:[] for k in ('parent','original','raw','rounded','original_effect','raw_effect','rounded_effect')}
        for start in range(0,len(parent),BLOCK):
            sl=slice(start,start+BLOCK);w=parent[sl].double();d=child[sl].double()-w
            residual=d-(d@q.T)@q
            candidate=(w+residual).to(parent.dtype);actual=candidate.double()-w
            projected[sl].copy_(candidate)
            for k,x in [('parent',w),('original',d),('raw',residual),('rounded',actual),
                        ('original_effect',p@d.T),('raw_effect',p@residual.T),('rounded_effect',p@actual.T)]:
                squares[k].append(float(x.square().sum()))
        norms={k:math.sqrt(math.fsum(vals)) for k,vals in squares.items()}
        size,full,raw,rounded=(norms[k] for k in ('parent','original','raw','rounded'))
        require(size>0 and 0<full/size<=MAX_RELATIVE and all(math.isfinite(x) for x in norms.values()),
                'bounded actual original native mutation')
        result=dict(contract=CONTRACT,parent_weight_sha256=tensor_sha(parent),original_weight_sha256=tensor_sha(child),
                    protected_activations_sha256=tensor_sha(protected),protected_positions=len(p),protected_rank=rank,
                    original_relative_change=full/size,unrounded_relative_change=raw/size,
                    repaired_relative_change=rounded/size,original_anchor_effect=norms['original_effect']/pn,
                    unrounded_anchor_effect=norms['raw_effect']/pn,rounded_anchor_effect=norms['rounded_effect']/pn,
                    training_steps=0,general_retention_proven=False,admission=False)
        def refused(reason):
            return {},dict(result,status='REFUSED',reason=reason)
        if not (0<rounded<full and raw>0 and norms['raw_effect']/pn/raw<=1e-6):
            return refused('no_bounded_nonzero_orthogonal_rounded_update')
        # Match ACTUAL rounded repaired norm; no tuning on held answers.
        alpha=rounded/full
        scaled=torch.empty_like(parent);scale_squares=[];scale_effect=[]
        for start in range(0,len(parent),BLOCK):
            sl=slice(start,start+BLOCK);w=parent[sl].double();d=child[sl].double()-w
            candidate=(w+alpha*d).to(parent.dtype);actual=candidate.double()-w
            scaled[sl].copy_(candidate)
            scale_squares.append(float(actual.square().sum()))
            scale_effect.append(float((p@actual.T).square().sum()))
        sn=math.sqrt(math.fsum(scale_squares));effect=math.sqrt(math.fsum(scale_effect))/pn
        result.update(matched_scale=alpha,matched_relative_change=sn/size,
                      norm_match_relative_error=abs(sn-rounded)/rounded,matched_anchor_effect=effect)
        if not (0<sn<full and abs(sn-rounded)<=MATCH_TOLERANCE*rounded
                and all(bool(torch.isfinite(x).all()) for x in (scaled,projected))
                and len({tensor_sha(x) for x in (parent,child,scaled,projected)})==4):
            return refused('rounded_norm_match_or_distinctness_failed')
        return dict(projected=projected,matched_scale=scaled),dict(result,status='CONSTRUCTED',
            projected_weight_sha256=tensor_sha(projected),matched_scale_weight_sha256=tensor_sha(scaled),
            lower_observed_anchor_effect_than_scale=result['rounded_anchor_effect']<effect,
            norm_match_tolerance=MATCH_TOLERANCE)
