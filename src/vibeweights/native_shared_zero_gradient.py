"""Factor the exact zero-residual native gradient across local learning bases.

Experimental diagnostic. Only zero residual is shareable: nonzero probes
must still use their own actual native forward/backward. No existing fit or
qualification is changed. All reference activations and gradients are pinned.
"""
import math,time
import torch
from .dialogue_learning import pin,require
from .native_aligned_offspring import assert_source
from .native_semantic_offspring import actual_ce,RANK
from .native_full_material import tensor_sha

CONTRACT='native-shared-zero-gradient-v1'

def check_basis(cache,a):
    require(isinstance(a,torch.Tensor) and a.shape==(RANK,cache.module.weight.shape[1])
            and a.dtype==torch.float32 and a.device.type=='cpu' and not a.requires_grad
            and bool(torch.isfinite(a).all()) and abs(float(a.norm())-1)<1e-6,
            'exact normalized frozen learning basis')

def zero(cache,a,*,capture=False):
    check_basis(cache,a)
    b=torch.zeros(cache.module.weight.shape[0],RANK,dtype=torch.float32,requires_grad=True)
    records=[]
    def hook(_m,args,y):
        require(isinstance(y,torch.Tensor) and isinstance(args[0],torch.Tensor),'native projection ABI')
        x=args[0].detach()
        z=(y.float()+(x.float()@a.T)@b.T).to(y.dtype)
        if capture:
            records.append((x.clone(),y.detach().clone(),z))
        return z
    start=time.monotonic();h=cache.module.register_forward_hook(hook)
    try:
        loss=actual_ce(cache.model,cache.examples)
        require(bool(torch.isfinite(loss)),'finite native zero objective')
        gradients=torch.autograd.grad(loss,(b,*[v[2] for v in records]))
    finally:h.remove()
    require(all(bool(torch.isfinite(g).all()) for g in gradients),'finite native zero gradients')
    rows=[dict(x=x,y=y,z=z.detach().clone(),grad=g.detach().clone())
          for (x,y,z),g in zip(records,gradients[1:],strict=True)]
    return float(loss.detach()),gradients[0].detach().clone(),rows,time.monotonic()-start

class ZeroResidualReference:
    def __init__(self,cache,a):
        assert_source(cache)
        self.cache=cache
        self.initial_basis_sha256=tensor_sha(a)
        self.ce,reference,self.rows,self.capture_seconds=zero(cache,a,capture=True)
        require(len(self.rows)==len(cache.rows),'complete native local gradient rows')
        for row,expected in zip(self.rows,cache.rows,strict=True):
            require(tensor_sha(row['x'])==tensor_sha(expected['projection_input'])
                    and tensor_sha(row['y'])==tensor_sha(row['z'])
                    and row['grad'].shape==row['z'].shape and row['grad'].dtype==row['z'].dtype,
                    'exact unchanged native zero-residual forward')
        self.identity=self._identity()
        replay=self.gradient(a)
        require(tensor_sha(replay)==tensor_sha(reference),'exact native first basis factorization')
        self.reference_gradient_sha256=tensor_sha(reference)
        self.verified_bases={self.initial_basis_sha256}
        assert_source(cache)
    def _identity(self):
        return pin(dict(contract=CONTRACT,parent=self.cache.parent_sha,cache=self.cache.cache_sha,
                        ce=self.ce,initial_basis=self.initial_basis_sha256,
                        rows=[{k:tensor_sha(v) for k,v in row.items()} for row in self.rows]))
    def assert_live(self):
        assert_source(self.cache)
        require(self.identity==self._identity(),'immutable exact native zero reference')
    def gradient(self,a):
        self.assert_live();check_basis(self.cache,a)
        b=torch.zeros(self.cache.module.weight.shape[0],RANK,dtype=torch.float32,requires_grad=True)
        outputs=[]
        for row in self.rows:
            z=(row['y'].float()+(row['x'].float()@a.T)@b.T).to(row['y'].dtype)
            require(tensor_sha(z)==tensor_sha(row['z']),'byte-exact unchanged native output for candidate basis')
            outputs.append(z)
        g=torch.autograd.grad(outputs,b,grad_outputs=[r['grad'] for r in self.rows])[0]
        require(bool(torch.isfinite(g).all()),'finite factored local gradient')
        return g.detach()
    def compare(self,a):
        """Independent full native backward validates this candidate only."""
        self.assert_live()
        start=time.monotonic();g=self.gradient(a);factor_seconds=time.monotonic()-start
        ce,actual,_,native_seconds=zero(self.cache,a)
        exact=tensor_sha(g)==tensor_sha(actual)
        self.assert_live()
        if exact and ce==self.ce:self.verified_bases.add(tensor_sha(a))
        return dict(basis_sha256=tensor_sha(a),native_ce=ce,ce_exact=ce==self.ce,
                    gradient_exact=exact,native_gradient_sha256=tensor_sha(actual),
                    factored_gradient_sha256=tensor_sha(g),
                    max_abs_error=float((g-actual).abs().max()),
                    native_seconds=native_seconds,factored_seconds=factor_seconds,
                    speedup=native_seconds/factor_seconds if min(native_seconds,factor_seconds)>0 else None)
    def receipt(self):
        self.assert_live()
        return dict(contract=CONTRACT,parent_state_sha256=self.cache.parent_sha,
                    cache_sha256=self.cache.cache_sha,reference_sha256=self.identity,
                    native_zero_ce=self.ce,capture_seconds=self.capture_seconds,
                    initial_basis_sha256=self.initial_basis_sha256,
                    initial_gradient_sha256=self.reference_gradient_sha256,
                    verified_bases=sorted(self.verified_bases),examples=len(self.rows),
                    nonzero_reference_reusable=False,training_steps=0,admission=False,
                    existing_qualification_changed=False)
