"""Training-only prompt-specific basis for an ordinary merged native weight.

First-answer positions are captured from separate, answer-free native
forwards. Contrast removes fixed negative prompt directions. No runtime
gating, held data, or universal semantic separation is asserted.
"""
import math
import torch
from .dialogue_learning import pin,require
from .native_aligned_offspring import RANK,assert_source
from .native_full_material import tensor_sha,state_sha
from .native_semantic_offspring import frob

MAX_PROMPTS=16
MAX_PREFIX=256

def capture(cache,ids):
    require(isinstance(ids,torch.Tensor) and ids.dtype==torch.long and ids.device.type=='cpu'
            and ids.ndim==2 and ids.shape[0]==1 and 0<ids.shape[1]<=MAX_PREFIX,'bounded answer-free native input')
    seen=[]
    def hook(_m,args):
        require(len(args)>0 and isinstance(args[0],torch.Tensor),'actual native projection input')
        seen.append(args[0].detach()[0,-1].clone())
    h=cache.module.register_forward_pre_hook(hook)
    try:
        with torch.no_grad():cache.model(input_ids=ids,attention_mask=torch.ones_like(ids),use_cache=False)
    finally:h.remove()
    require(len(seen)==1 and seen[0].shape==(cache.module.weight.shape[1],)
            and bool(torch.isfinite(seen[0]).all()),'exact native final prompt position')
    return seen[0]

def canonical(x):
    require(x.ndim==2 and len(x)>=RANK and x.shape[1]>=RANK and bool(torch.isfinite(x).all()),
            'bounded finite prompt directions')
    _,s,v=torch.linalg.svd(x.double(),full_matrices=False)
    require(float(s[0])>0 and float(s[RANK-1])>float(s[0])*1e-8,'sufficient actual prompt rank')
    return v[:RANK].contiguous()

def normalize(a):
    a=a.float().contiguous()
    for i in range(RANK):
        if float(a[i,int(a[i].abs().argmax())])<0:a[i].neg_()
    return a/a.norm()

class PromptBasis:
    def __init__(self,cache,negative_ids):
        assert_source(cache)
        require(RANK<=len(cache.examples)<=MAX_PROMPTS and 1<=len(negative_ids)<=MAX_PROMPTS
                and cache.module.weight.shape[1]>len(negative_ids)+RANK,'bounded prompt-specific basis cohort')
        self.cache=cache
        self.positive_ids=[]
        for e in cache.examples:
            # Teacher forcing: prompt length = seq length - target count + 1.
            n=e['input_ids'].shape[1]-len(e['target_ids'])+1
            require(0<n<=MAX_PREFIX,'exact answer-free training prefix')
            self.positive_ids.append(e['input_ids'][:,:n].clone())
        self.negative_ids=[v.detach().clone() for v in negative_ids]
        pp=[tensor_sha(x) for x in self.positive_ids];nn=[tensor_sha(x) for x in self.negative_ids]
        require(len(pp)==len(set(pp)) and len(nn)==len(set(nn)) and not set(pp)&set(nn),
                'distinct positive and negative training prefixes')
        self.positive=torch.stack([capture(cache,x) for x in self.positive_ids])
        self.negative=torch.stack([capture(cache,x) for x in self.negative_ids])
        self.identity=self._identity()
        assert_source(cache)
    def _identity(self):
        return pin(dict(contract='native-prompt-specific-basis-v1',parent=self.cache.parent_sha,
             cache=self.cache.cache_sha,positive_prefixes=[tensor_sha(x) for x in self.positive_ids],
             negative_prefixes=[tensor_sha(x) for x in self.negative_ids],
             positive_activations=tensor_sha(self.positive),negative_activations=tensor_sha(self.negative)))
    def assert_live(self):
        assert_source(self.cache)
        require(self.identity==self._identity(),'immutable exact native prompt cohort')
    def direction(self,kind):
        self.assert_live()
        require(kind in ('prompt-first','prompt-contrastive'),'fixed prompt basis mode')
        p=self.positive.double();n=self.negative.double()
        _,s,v=torch.linalg.svd(n,full_matrices=False)
        require(float(s[0])>0 and float(p.norm())>0,'nondegenerate native prompt spans')
        q=v[:int((s>s[0]*1e-8).sum())]
        residual=p-(p@q.T)@q
        if kind=='prompt-first':a=canonical(p)
        else:
            a=canonical(residual);a=a-(a@q.T)@q
            a=torch.linalg.qr(a.T,mode='reduced').Q.T
        a=normalize(a)
        pe=float((p@a.double().T).norm()/p.norm())
        ne=float((n@a.double().T).norm()/n.norm())
        require(all(math.isfinite(x) for x in (pe,ne)) and pe>0
                and (kind!='prompt-contrastive' or ne<=1e-6),'bounded prompt direction leakage')
        return a,dict(contract='native-prompt-specific-basis-v1',kind=kind,
            cohort_sha256=self.identity,basis_sha256=tensor_sha(a),positive_positions=len(p),negative_positions=len(n),
            negative_rank=len(q),retained_prompt_energy=float(residual.norm()/p.norm())**2,
            positive_normalized_effect=pe,negative_normalized_effect=ne,
            negative_to_positive_effect=ne/pe,general_scope_proven=False)
    def rounded_effect(self,w):
        self.assert_live()
        original=self.cache.module.weight.detach()
        require(w.shape==original.shape and w.dtype==original.dtype and bool(torch.isfinite(w).all()),'rounded weight ABI')
        delta=w.double()-original.double()
        require(float(delta.norm())>0,'nonzero native candidate')
        def effect(x):
            x=x.double()
            require(float(x.norm())>0,'nondegenerate prompt rows')
            return float((x@delta.T).norm()/x.norm())
        p,n=effect(self.positive),effect(self.negative)
        return dict(weight_sha256=tensor_sha(w),positive_effect=p,negative_effect=n,
                    negative_to_positive_effect=n/p if p>0 else None,general_scope_proven=False)
