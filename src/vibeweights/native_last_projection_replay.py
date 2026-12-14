"""Exact-checked frozen final-layer replay for a narrowly scoped native learner.

Only last MLP down projection may be varied. All upstream tensors are
frozen. Cache captured from actual native full forwards, never from a
different model, approximate feature extractor, or held evaluation input.
A failed parity check refuses the cache; no fallback silently accepted.
"""
import math
import time
import torch
import torch.nn.functional as F
from .dialogue_learning import require
from .native_semantic_offspring import actual_ce,RANK
from .native_full_material import state_sha,tensor_sha
from .dialogue_learning import pin

CONTRACT='native-last-projection-replay-v1'

class LastProjectionReplay:
    def __init__(self,model,examples):
        require(not model.training and all(p.device.type=='cpu' and not p.requires_grad for p in model.parameters())
                and 1<=len(examples)<=16,'frozen bounded native source')
        self.model=model;self.examples=examples
        last=model.model.layers[-1]
        self.module=last.mlp.down_proj;self.norm=model.model.norm;self.head=model.lm_head
        require(isinstance(self.module,torch.nn.Linear) and not self.module.training,'final native linear projection')
        self.parent_sha=state_sha(model);self.rows=[];self.capture_seconds=0.
        start=time.monotonic()
        for e in examples:
            ids=e['input_ids'];targets=e['target_ids'];seen={}
            require(ids.ndim==2 and ids.shape[0]==1 and 0<len(targets)<=ids.shape[1]<=768,
                    'bounded actual teacher-forcing sequence')
            def grab(name):
                def pre(module,args):
                    require(name not in seen and len(args)>=1 and isinstance(args[0],torch.Tensor),'exact native capture')
                    seen[name]=args[0].detach().clone()
                return pre
            def output(module,args,y):
                require('projection_output' not in seen and isinstance(y,torch.Tensor),'exact native projection output')
                seen['projection_output']=y.detach().clone()
            hs=[last.post_attention_layernorm.register_forward_pre_hook(grab('residual')),
                self.module.register_forward_pre_hook(grab('projection_input')),
                self.module.register_forward_hook(output),
                self.norm.register_forward_pre_hook(grab('norm_input'))]
            try:
                with torch.no_grad():
                    logits=model(input_ids=ids,attention_mask=torch.ones_like(ids),use_cache=False).logits
            finally:
                for h in hs:h.remove()
            require(set(seen)=={'residual','projection_input','projection_output','norm_input'}
                    and torch.equal(seen['residual']+seen['projection_output'],seen['norm_input']),
                    'native last-layer residual identity')
            row=dict(residual=seen['residual'],projection_input=seen['projection_input'],targets=targets.detach().clone())
            with torch.no_grad():
                replay=self._logits(row)
                require(logits.shape==replay.shape and torch.equal(logits.float(),replay.float()),
                        'exact native full vocabulary replay logits')
            self.rows.append(row)
        self.capture_seconds=time.monotonic()-start
        require(state_sha(model)==self.parent_sha,'immutable source capture')
        self.cache_sha=self._cache_identity()
        self.qualified=False

    def _cache_identity(self):
        return pin(dict(source=self.parent_sha,rows=[{k:tensor_sha(v) for k,v in row.items()} for row in self.rows],
                        examples=[{k:tensor_sha(e[k]) for k in ('input_ids','target_ids')} for e in self.examples]))

    def _logits(self,row):
        y=self.module(row['projection_input'])
        return self.head(self.norm(row['residual']+y))

    def loss(self):
        terms=[]
        for row in self.rows:
            logits=self._logits(row);t=row['targets']
            terms.append(F.cross_entropy(logits[0,-len(t):].float(),t,reduction='sum'))
        return sum(terms)/sum(len(r['targets']) for r in self.rows)

    def verify_gradients(self,seed=518):
        """Actual native vs replay loss/gradient at zero and nonzero residual.
        A deterministic bounded nonzero probe is not training or a weight write.
        """
        require(state_sha(self.model)==self.parent_sha and self.cache_sha==self._cache_identity(),'exact cache parent state and input identity')
        w=self.module.weight;outdim,indim=w.shape
        require(min(outdim,indim)>=RANK,'bounded rank')
        g=torch.Generator().manual_seed(seed)
        a=torch.randn(RANK,indim,generator=g);a=a/a.norm()
        cases=[];start=time.monotonic()
        for mode in ('zero','nonzero'):
            b=torch.zeros(outdim,RANK) if mode=='zero' else torch.randn(outdim,RANK,generator=g)*.001
            b.requires_grad_(True)
            def hook(_m,args,y):
                return (y.float()+(args[0].float()@a.T)@b.T).to(y.dtype)
            h=self.module.register_forward_hook(hook)
            try:
                t=time.monotonic();native=actual_ce(self.model,self.examples);ng=torch.autograd.grad(native,b)[0];native_seconds=time.monotonic()-t
                t=time.monotonic();cached=self.loss();cg=torch.autograd.grad(cached,b)[0];cache_seconds=time.monotonic()-t
            finally:h.remove()
            require(bool(torch.isfinite(ng).all()) and float(native.detach())==float(cached.detach())
                    and torch.equal(ng,cg),'exact full native CE and local gradient replay parity')
            cases.append(dict(mode=mode,ce=float(native.detach()),gradient_norm=float(ng.norm()),
                              gradient_exact=True,native_seconds=native_seconds,replay_seconds=cache_seconds))
        require(state_sha(self.model)==self.parent_sha,'native source unchanged by parity probes')
        self.qualified=True
        return dict(contract=CONTRACT,parent_state_sha256=self.parent_sha,examples=len(self.rows),
                    capture_seconds=self.capture_seconds,parity_seconds=time.monotonic()-start,cache_sha256=self.cache_sha,
                    cases=cases,all_logits_exact=True,all_gradients_exact=True,training_steps=0,admission=False)

    def fit(self,*,steps,seed=518):
        """Optional future use, subject to caller's separate experiment authority."""
        from .native_semantic_offspring import construct
        require(self.qualified and state_sha(self.model)==self.parent_sha and self.cache_sha==self._cache_identity(),
                'exact parity-qualified immutable cache')
        result=construct(self.module,self.loss,steps=steps,seed=seed)
        require(state_sha(self.model)==self.parent_sha,'unchanged native source during cached fit')
        return result
