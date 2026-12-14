"""Prospective target-only full-vocabulary replay and FP32 GEMM backward.
No optimization path may fit until exact native gradient and loss parity on
its own material. Frozen head, no surrogate targets or vocabulary reduction.
"""
import time
import torch
import torch.nn.functional as F
from .dialogue_learning import require
from .native_last_projection_replay import LastProjectionReplay
from .native_full_material import state_sha
from .native_semantic_offspring import RANK,actual_ce

MODES=('target-native','target-fp32-backward')
class FrozenHeadFP32(torch.autograd.Function):
    @staticmethod
    def forward(ctx,x,w,bias):
        require(not w.requires_grad and (bias is None or not bias.requires_grad),'frozen output head')
        ctx.save_for_backward(w)
        return F.linear(x,w,bias)
    @staticmethod
    def backward(ctx,grad):
        (w,)=ctx.saved_tensors
        # The exact native BF16 head forward is retained. Only the frozen
        # weight transpose multiply is implemented via FP32 BLAS. A cast
        # back to the original activation dtype is mandatory.
        with torch.no_grad():
            result=grad.float()@w.float()
        return result.to(grad.dtype),None,None

class TargetTailReplay(LastProjectionReplay):
    def __init__(self,model,examples):
        super().__init__(model,examples)
        require(isinstance(self.head,torch.nn.Linear) and not self.head.weight.requires_grad,
                'frozen native linear vocabulary head')
        self.qualified_modes=set()
    def target_logits(self,row,mode):
        require(mode in MODES,'fixed replay mode')
        # Preserve the projection and norm shapes and their native kernels.
        # Only the output head omits positions absent from the objective.
        n=len(row['targets'])
        y=self.module(row['projection_input'])
        h=self.norm(row['residual']+y)[:,-n:,:].contiguous()
        if mode=='target-native':
            return self.head(h)
        return FrozenHeadFP32.apply(h,self.head.weight,self.head.bias)
    def target_loss(self,mode):
        terms=[]
        for row in self.rows:
            t=row['targets']
            logits=self.target_logits(row,mode)
            terms.append(F.cross_entropy(logits[0].float(),t,reduction='sum'))
        return sum(terms)/sum(len(r['targets']) for r in self.rows)
    def qualify(self,seed=519):
        require(state_sha(self.model)==self.parent_sha and self.cache_sha==self._cache_identity(),
                'exact immutable native cache')
        self.qualified_modes.clear()
        w=self.module.weight;outdim,indim=w.shape
        g=torch.Generator().manual_seed(seed)
        a=torch.randn(RANK,indim,generator=g);a=a/a.norm()
        cases=[]
        for kind in ('zero','nonzero'):
            b=torch.zeros(outdim,RANK) if kind=='zero' else torch.randn(outdim,RANK,generator=g)*.001
            b.requires_grad_(True)
            def hook(_m,args,y):
                return (y.float()+(args[0].float()@a.T)@b.T).to(y.dtype)
            h=self.module.register_forward_hook(hook)
            try:
                # Compare actual full native model, not just another cache.
                t=time.monotonic();native=actual_ce(self.model,self.examples)
                ng=torch.autograd.grad(native,b)[0];native_seconds=time.monotonic()-t
                require(bool(torch.isfinite(ng).all()),'finite native reference gradient')
                ref=float(native.detach());del native
                row=dict(mode=kind,native_seconds=native_seconds,native_ce=ref,comparisons={})
                for mode in MODES:
                    with torch.no_grad():
                        logits_exact=all(torch.equal(self._logits(x)[:,-len(x['targets']):,:],
                                                     self.target_logits(x,mode)) for x in self.rows)
                    t=time.monotonic();loss=self.target_loss(mode)
                    grad=torch.autograd.grad(loss,b)[0];seconds=time.monotonic()-t
                    finite=bool(torch.isfinite(grad).all())
                    reference_norm=float(ng.double().norm());gradient_norm=float(grad.double().norm())
                    diff_norm=float((ng.double()-grad.double()).norm())
                    similarity=float(torch.nn.functional.cosine_similarity(ng.double().reshape(1,-1),grad.double().reshape(1,-1),dim=1)[0]) if reference_norm>0 and gradient_norm>0 else None
                    row['comparisons'][mode]=dict(logits_exact=logits_exact,ce=float(loss.detach()),
                        gradient_reference_norm=reference_norm,gradient_norm=gradient_norm,
                        gradient_relative_l2=(diff_norm/reference_norm if reference_norm>0 else None),gradient_cosine=similarity,
                        ce_exact=float(loss.detach())==ref,gradient_exact=torch.equal(ng,grad),
                        gradient_max_abs_error=float((ng-grad).abs().max()),finite=finite,
                        seconds=seconds,speedup=(native_seconds/seconds if seconds>0 and native_seconds>0 else None))
                    del loss,grad
                cases.append(row)
            finally:h.remove()
        require(state_sha(self.model)==self.parent_sha and self.cache_sha==self._cache_identity(),
                'immutable source and cache')
        self.qualified_modes={mode for mode in MODES if all(all(r['comparisons'][mode][k]
            for k in ('logits_exact','ce_exact','gradient_exact','finite')) for r in cases)}
        return dict(contract='native-target-tail-replay-v1',cases=cases,qualified_modes=sorted(self.qualified_modes),
            parent_state_sha256=self.parent_sha,cache_sha256=self.cache_sha,capture_seconds=self.capture_seconds,
            training_steps=0,admission=False)
    def fit_target(self,mode,*,steps,seed=519):
        from .native_semantic_offspring import construct
        require(mode in self.qualified_modes and state_sha(self.model)==self.parent_sha
                and self.cache_sha==self._cache_identity(),'exact parity-qualified target tail')
        result=construct(self.module,lambda:self.target_loss(mode),steps=steps,seed=seed)
        require(state_sha(self.model)==self.parent_sha,'immutable parent during target fit')
        return result
