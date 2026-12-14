"""Training-only native parent-distribution rehearsal.

A separate experimental local operator: full vocabulary CE on new lessons
plus KL(parent || candidate) on distinct, fixed parent rehearsal paths.
No teacher or retrieval at inference; no production authorization.
"""
import math,time
import torch
import torch.nn.functional as F
from .dialogue_learning import pin,require
from .native_aligned_offspring import assert_source,basis,STEPS,CAP,LR,RANK,SEED
from .native_semantic_offspring import frob
from .native_full_material import tensor_sha,state_sha
from .native_approximate_trajectory import RELATIVE_GRADIENT_LIMIT,COSINE_MIN

CONTRACT='native-distribution-rehearsal-v1'
KL_WEIGHT=2.
CHECKPOINTS=(4,8,16)

class Rehearsal:
    def __init__(self,learning,anchors):
        assert_source(learning);assert_source(anchors)
        require(learning.model is anchors.model and learning.module is anchors.module
                and learning.cache_sha!=anchors.cache_sha,'same native parent, distinct rehearsal paths')
        lp={tensor_sha(e['input_ids']) for e in learning.examples}
        ap={tensor_sha(e['input_ids']) for e in anchors.examples}
        require(not lp&ap and sum(len(r['targets']) for r in anchors.rows)<=128,
                'disjoint bounded training and rehearsal paths')
        self.learning=learning;self.anchors=anchors
        self.model=learning.model;self.module=learning.module
        with torch.no_grad():
            # Cache capture already checked exact full native logits. Keep
            # the full vocabulary distributions, not top-k target labels.
            self.reference=[F.log_softmax(anchors._logits(r)[0,-len(r['targets']):].float(),dim=-1).detach()
                            for r in anchors.rows]
        require(all(bool(torch.isfinite(x).all()) for x in self.reference),'finite native parent distributions')
        self.identity=self._identity()
    def _identity(self):
        return pin(dict(contract=CONTRACT,parent=self.learning.parent_sha,
             learning=self.learning.cache_sha,anchors=self.anchors.cache_sha,
             reference=[tensor_sha(x) for x in self.reference],kl_weight=KL_WEIGHT))
    def assert_live(self):
        assert_source(self.learning);assert_source(self.anchors)
        require(self._identity()==self.identity,'exact fixed parent distributions')
    def _logits(self,cache,i,native):
        if native:
            e=cache.examples[i];ids=e['input_ids']
            return self.model(input_ids=ids,attention_mask=torch.ones_like(ids),use_cache=False).logits[0,-len(e['target_ids']):]
        return cache.target_logits(cache.rows[i],'target-fp32-backward')[0]
    def terms(self,native,*,pins=False):
        ce=[];kl=[];digests=[]
        for i,r in enumerate(self.learning.rows):
            logits=self._logits(self.learning,i,native)
            if pins:digests.append(tensor_sha(logits))
            ce.append(F.cross_entropy(logits.float(),r['targets'],reduction='sum'))
        for i,r in enumerate(self.anchors.rows):
            logits=self._logits(self.anchors,i,native)
            if pins:digests.append(tensor_sha(logits))
            logq=F.log_softmax(logits.float(),dim=-1)
            kl.append(F.kl_div(logq,self.reference[i],reduction='sum',log_target=True))
        return (sum(ce)/sum(len(x['targets']) for x in self.learning.rows),
                sum(kl)/sum(len(x['targets']) for x in self.anchors.rows),digests)
    def probe(self,a):
        self.assert_live()
        require(a.shape==(RANK,self.module.weight.shape[1]) and a.dtype==torch.float32
                and abs(float(a.norm())-1)<1e-6 and bool(torch.isfinite(a).all()),'exact normalized native basis')
        g=torch.Generator().manual_seed(SEED+1);cases=[]
        for mode in ('zero','nonzero'):
            b=torch.zeros(self.module.weight.shape[0],RANK) if mode=='zero' else torch.randn(self.module.weight.shape[0],RANK,generator=g)*.001
            b.requires_grad_(True)
            h=self.module.register_forward_hook(lambda _m,args,y:(y.float()+(args[0].float()@a.T)@b.T).to(y.dtype))
            try:
                native_ce,native_kl,np=self.terms(True,pins=True)
                ng=torch.autograd.grad(native_ce+KL_WEIGHT*native_kl,b)[0].double()
                nce,nkl=float(native_ce.detach()),float(native_kl.detach())
                del native_ce,native_kl
                fast_ce,fast_kl,fp=self.terms(False,pins=True)
                fg=torch.autograd.grad(fast_ce+KL_WEIGHT*fast_kl,b)[0].double()
                fce,fkl=float(fast_ce.detach()),float(fast_kl.detach())
                norm=float(ng.norm());fnorm=float(fg.norm())
                finite=bool(torch.isfinite(ng).all() and torch.isfinite(fg).all()) and all(math.isfinite(x) for x in (nce,nkl,fce,fkl))
                rel=float((ng-fg).norm())/norm if finite and norm>0 else None
                cos=float(F.cosine_similarity(ng.flatten()[None],fg.flatten()[None],dim=1)[0]) if finite and min(norm,fnorm)>0 else None
                passed=bool(finite and np==fp and nce==fce and nkl==fkl and rel is not None
                            and cos is not None and rel<=RELATIVE_GRADIENT_LIMIT and cos>=COSINE_MIN)
                cases.append(dict(mode=mode,logits_exact=np==fp,ce_exact=nce==fce,kl_exact=nkl==fkl,
                    native_ce=nce,native_kl=nkl,relative_l2=rel,cosine=cos,
                    gradient_exact=torch.equal(ng,fg),passed=passed))
            finally:h.remove()
        self.assert_live()
        return dict(contract=CONTRACT,basis_sha256=tensor_sha(a),reference_sha256=self.identity,
                    cases=cases,passed=all(x['passed'] for x in cases),exact_mode_qualified=False)
    def fit(self,*,permit_approximate_research=False):
        require(permit_approximate_research is True,'explicit disposable approximate rehearsal research')
        self.assert_live();a=basis(self.learning,'aligned');probe=self.probe(a)
        result=dict(contract=CONTRACT,basis='aligned-rehearsal',probe=probe,steps=0,rank=RANK,
                    relative_cap=CAP,lr=LR,kl_weight=KL_WEIGHT,seed=SEED,
                    parent_state_sha256=self.learning.parent_sha,reference_sha256=self.identity,
                    admission=False,formal_qualification=False)
        if not probe['passed']:
            return None,dict(result,status='PROBE_REFUSED',source_unchanged=True)
        w=self.module.weight.detach();before=w.clone();size=frob(w)
        require(math.isfinite(size) and size>0,'nondegenerate native weight')
        b=torch.zeros(w.shape[0],RANK,requires_grad=True);opt=torch.optim.Adam([b],lr=LR)
        with torch.no_grad():ce,kl,_=self.terms(False);baseline=float(ce);initial_kl=float(kl)
        require(math.isfinite(baseline) and abs(initial_kl)<=1e-6,'unchanged native rehearsal reference')
        trajectory=[]
        h=self.module.register_forward_hook(lambda _m,args,y:(y.float()+(args[0].float()@a.T)@b.T).to(y.dtype))
        try:
            with torch.no_grad():ce,kl,_=self.terms(False)
            require(float(ce)==baseline and float(kl)==initial_kl,'zero residual objective parity')
            for i in range(1,STEPS+1):
                opt.zero_grad(set_to_none=True);ce,kl,_=self.terms(False)
                objective=ce+KL_WEIGHT*kl
                require(bool(torch.isfinite(objective)),'finite native rehearsal objective')
                objective.backward();require(b.grad is not None and bool(torch.isfinite(b.grad).all()),'finite local gradient')
                opt.step()
                with torch.no_grad():
                    n=frob(b);limit=CAP*size/frob(a)
                    if n>limit:b.mul_(limit/n)
                    if i in CHECKPOINTS:
                        c,k,_=self.terms(False)
                        trajectory.append(dict(step=i,ce=float(c),anchor_kl=float(k),objective=float(c+KL_WEIGHT*k)))
        finally:h.remove()
        require(torch.equal(w,before),'original projection untouched')
        with torch.no_grad():
            raw=b.detach()@a;candidate=(w.float()+raw).to(w.dtype)
            relative=frob(candidate.float()-w.float())/size
            if relative>CAP:
                candidate=(w.float()+raw*.95).to(w.dtype);relative=frob(candidate.float()-w.float())/size
        require(0<relative<=CAP and bool(torch.isfinite(candidate).all()),'bounded rounded native candidate')
        self.assert_live()
        return candidate,dict(result,status='CONSTRUCTED',steps=STEPS,baseline_ce=baseline,initial_anchor_kl=initial_kl,
            trajectory=trajectory,realized_relative_change=relative,candidate_weight_sha256=tensor_sha(candidate),
            source_unchanged=True,learning_token_exposures=STEPS*sum(len(x['targets']) for x in self.learning.rows),
            rehearsal_token_exposures=STEPS*sum(len(x['targets']) for x in self.anchors.rows),
            actual_merged_ce_required=True)
    def merged_measurement(self,weight):
        """Actual native full-model readout on training/rehearsal only."""
        self.assert_live();original=self.module.weight.detach().clone()
        require(weight.dtype==original.dtype and weight.shape==original.shape and bool(torch.isfinite(weight).all()),'native candidate ABI')
        try:
            with torch.no_grad():
                self.module.weight.copy_(weight);ce,kl,_=self.terms(True)
                result=dict(merged_native_ce=float(ce),merged_native_anchor_kl=float(kl),
                            state_sha256=state_sha(self.model),weight_sha256=tensor_sha(weight))
            require(all(math.isfinite(result[x]) for x in ('merged_native_ce','merged_native_anchor_kl')),
                    'finite actual merged objectives')
        finally:
            with torch.no_grad():self.module.weight.copy_(original)
        self.assert_live()
        return result
