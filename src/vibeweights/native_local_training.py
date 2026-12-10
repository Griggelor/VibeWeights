"""Explicit local training boundary for frozen native causal decoders.

Research-only, no semantic routing, teacher selection, admission or persistence.
Only FP32 side material is updated. The existing native generation lease is
shared. Frozen suffix differentiation is allowed; the prefix is detached.
"""
import math
import torch
from torch import nn
from torch.nn import functional as F
from .abi import ContractError
from .causal_instruction import CausalInstructionAdapter,MAX_PREFIX
from .native_cached_language import _model_lease,_hidden,_native_residual


class _NativeCastResidual(torch.autograd.Function):
    """Use the exact inference forward and an explicit cast-gradient surrogate.

    BF16 rounding is discrete. Backward uses the usual floating cast gradient
    (identity to the FP32 delta), including at zero. This is not a claim of
    an exact derivative through BF16 rounding. Native state is detached.
    """
    @staticmethod
    def forward(ctx,h,delta,max_fraction):
        return _native_residual(h,delta,max_fraction)

    @staticmethod
    def backward(ctx,grad):
        return None,grad.float(),None


class NativeLocalTrainingBoundary:
    """One bounded, transactional local SGD step with no momentum or source update.

    The caller owns evidence, target construction and qualification. Training
    inputs are explicit token sequences, not a second language runtime. Do not
    use the underlying model concurrently outside the trusted native lease.
    """
    def __init__(self,model,adapter,*,source_layer,target_layer,vocab_size,
                 native_dtype=torch.float32,logits_dtype=torch.float32,
                 prefix_limit=MAX_PREFIX):
        layers=getattr(getattr(model,'model',None),'layers',None)
        if (not isinstance(model,nn.Module) or model.training
                or type(adapter) is not CausalInstructionAdapter
                or not isinstance(layers,nn.ModuleList)
                or type(source_layer) is not int or type(target_layer) is not int
                or not 0<=source_layer<target_layer<len(layers)
                or native_dtype not in (torch.float32,torch.bfloat16)
                or logits_dtype not in (torch.float32,native_dtype)
                or type(vocab_size) is not int or not 2<=vocab_size<=300000
                or type(prefix_limit) is not int or not 2<=prefix_limit<=MAX_PREFIX):
            raise ContractError('local native training configuration')
        self._model=model;self._adapter=adapter;self._layers=layers
        self._source=source_layer;self._target=target_layer;self._vocab=vocab_size
        self._dtype=native_dtype;self._logits=logits_dtype;self._limit=prefix_limit
        params=tuple(model.parameters())
        if not params:raise ContractError('native model parameters required')
        self._device=params[0].device;self._lock=_model_lease(model)
        self._signature=self._source_signature()
        self._binding()

    def _source_signature(self):
        # Cheap per-step mutation/identity guard. Actual experiment checkpoints
        # must independently hash the full model state before and after runs.
        return tuple((name,id(t),t._version,t.dtype,t.device,tuple(t.shape))
                     for name,t in (*self._model.named_parameters(),*self._model.named_buffers()))

    def _binding(self):
        m,a=self._model,self._adapter
        params=tuple(m.parameters());local=tuple(a.parameters())
        if (any(x.training for x in m.modules())
                or getattr(m.model,'layers',None) is not self._layers
                or not params or not local or not a.training
                or any(p.requires_grad or p.grad is not None or p.dtype!=self._dtype
                       or p.device!=self._device for p in params)
                or any(not p.requires_grad or p.grad is not None or p.dtype!=torch.float32
                       or p.device!=self._device or not torch.isfinite(p).all() for p in local)
                or set(map(id,params))&set(map(id,local))
                or self._source_signature()!=self._signature):
            raise ContractError('local training frozen binding changed')
        return local

    def _sequence(self,prompt,target):
        if (type(prompt) is not tuple or type(target) is not tuple or not prompt or not target
                or len(prompt)+len(target)-1>self._limit
                or any(type(t) is not int or not 0<=t<self._vocab for t in prompt+target)):
            raise ContractError('local training token budget')
        return (torch.tensor([prompt+target[:-1]],dtype=torch.long,device=self._device),
                torch.tensor(target,dtype=torch.long,device=self._device))

    def _loss(self,x,y,prompt_len,*,gradient):
        state={};handles=[];calls=[0,0];a=self._adapter
        def read(_m,_args,out):
            h=_hidden(out,self._dtype)
            if h.requires_grad:raise ContractError('gradient in frozen prefix')
            calls[0]+=1;state['source']=h.detach().float()
        def write(_m,_args,out):
            h=_hidden(out,self._dtype)
            if calls!=[1,0] or h.requires_grad:
                raise ContractError('causal local training boundary')
            calls[1]+=1;h=h.detach()
            delta=a(state['source'],h.float())
            if gradient:
                value=_NativeCastResidual.apply(h,delta,a.max_fraction)
            else:
                value=_native_residual(h,delta,a.max_fraction)
            state['realized']=float((value.detach().double()-h.double()).norm(dim=-1).max())
            return (value,*out[1:]) if isinstance(out,tuple) else value
        try:
            handles.append(self._layers[self._source].register_forward_hook(read))
            handles.append(self._layers[self._target].register_forward_hook(write))
            with torch.set_grad_enabled(gradient):
                out=self._model(input_ids=x,attention_mask=torch.ones_like(x),use_cache=False)
                logits=out.logits
                if (calls!=[1,1] or not isinstance(logits,torch.Tensor)
                        or logits.shape!=(1,x.shape[1],self._vocab) or logits.dtype!=self._logits
                        or logits.requires_grad!=gradient):
                    raise ContractError('local training native logit binding')
                # Predict complete supplied continuation incl. EOS, if present,
                # from each preceding position. No loss on prompt-only tokens.
                selected=logits[0,prompt_len-1:].float()
                if selected.shape!=(y.numel(),self._vocab) or not torch.isfinite(selected).all():
                    raise ContractError('local training continuation alignment')
                loss=F.cross_entropy(selected,y)
                if not torch.isfinite(loss):
                    raise ContractError('local training nonfinite loss')
            return loss,state['realized']
        finally:
            for handle in handles:handle.remove()

    @staticmethod
    def _gradients(loss,params):
        gradients=torch.autograd.grad(loss,params,allow_unused=False)
        if any(g.dtype!=torch.float32 or not torch.isfinite(g).all() for g in gradients):
            raise ContractError('local training nonfinite gradient or precision')
        norm=math.sqrt(sum(float(g.detach().double().square().sum()) for g in gradients))
        if not math.isfinite(norm) or norm<=0:
            raise ContractError('local training missing gradient')
        return gradients,norm

    def inspect_gradient(self,prompt,target):
        """Read-only native suffix differentiation; no optimizer or update.

        Technical diagnostic, not a successful training step. Shares the
        exact native lease, loss path and local gradient contract with step.
        """
        if torch.is_inference_mode_enabled():
            raise ContractError('local gradient inference mode')
        x,y=self._sequence(prompt,target)
        if not self._lock.acquire(blocking=False):
            raise ContractError('native model busy')
        try:
            params=self._binding()
            named=tuple(self._adapter.named_parameters())
            if tuple(id(p) for _,p in named)!=tuple(id(p) for p in params):
                raise ContractError('local gradient parameter identity')
            versions=tuple(p._version for p in params)
            snapshots=tuple(p.detach().clone() for p in params)
            loss,residual=self._loss(x,y,len(prompt),gradient=True)
            gradients,norm=self._gradients(loss,params)
            after=self._binding()
            if (tuple(map(id,after))!=tuple(map(id,params))
                    or tuple(p._version for p in params)!=versions
                    or any(not torch.equal(p,v) for p,v in zip(params,snapshots))):
                raise ContractError('read-only gradient material changed')
            return dict(loss=float(loss.detach()),residual=residual,gradient_norm=norm,
                parameter_gradient_norms={name:float(g.detach().double().norm())
                    for (name,_),g in zip(named,gradients)},target_tokens=y.numel(),
                steps=0,local_parameters_updated=0,source_parameters_updated=0)
        finally:
            self._lock.release()

    def step(self,prompt,target,*,learning_rate=.01,max_grad_norm=1.):
        """Return before/after measured loss, gradient and realized residual.

        A finite update is not a scientific pass. Any post-update failure
        restores all local parameters byte-for-byte; source mutations are
        detected, not repaired. No optimizer state is retained.
        """
        if (torch.is_inference_mode_enabled()
                or type(learning_rate) not in (int,float) or not math.isfinite(learning_rate)
                or not 0<learning_rate<=1
                or type(max_grad_norm) not in (int,float) or not math.isfinite(max_grad_norm)
                or not 0<max_grad_norm<=100):
            raise ContractError('local training step budget')
        x,y=self._sequence(prompt,target)
        if not self._lock.acquire(blocking=False):
            raise ContractError('native model busy')
        params=();saved=None
        try:
            params=self._binding()
            saved=tuple(p.detach().clone() for p in params)
            before,residual_before=self._loss(x,y,len(prompt),gradient=True)
            gradients,norm=self._gradients(before,params)
            scale=min(1.,max_grad_norm/norm)
            self._binding()
            with torch.no_grad():
                for p,g in zip(params,gradients):
                    p.add_(g,alpha=-float(learning_rate)*scale)
            self._binding()
            if all(torch.equal(p,old) for p,old in zip(params,saved)):
                raise ContractError('local training no representable update')
            after,residual_after=self._loss(x,y,len(prompt),gradient=False)
            self._binding()
            return dict(loss_before=float(before.detach()),loss_after=float(after),
                        gradient_norm=norm,clip_scale=scale,
                        residual_before=residual_before,residual_after=residual_after,
                        steps=1,target_tokens=y.numel(),source_parameters_updated=0)
        except BaseException:
            if saved is not None:
                with torch.no_grad():
                    for p,old in zip(params,saved):p.copy_(old)
            raise
        finally:
            self._lock.release()


    def contrastive_step(self,prompt,positive,negative,*,learning_rate=.01,
                         max_grad_norm=1.,contrast_weight=1.,margin=.5):
        """One local SGD step with an explicit equal-length wrong continuation.

        J = CE(positive) + weight * softplus(margin + CE(positive) - CE(negative)).
        Native suffix gradients are weighted at graph output and calculated
        serially at the same frozen local state, then summed. No simultaneous two-model graphs,
        retained optimizer state, inference-time answer selection, or source update.
        All post-update failures restore local parameter values byte-for-byte.
        """
        if (torch.is_inference_mode_enabled()
                or type(learning_rate) not in (int,float) or not math.isfinite(learning_rate)
                or not 0<learning_rate<=1
                or type(max_grad_norm) not in (int,float) or not math.isfinite(max_grad_norm)
                or not 0<max_grad_norm<=100
                or type(contrast_weight) not in (int,float) or not math.isfinite(contrast_weight)
                or not 0<contrast_weight<=4
                or type(margin) not in (int,float) or not math.isfinite(margin)
                or not 0<=margin<=4):
            raise ContractError('contrastive local step budget')
        xp,yp=self._sequence(prompt,positive)
        xn,yn=self._sequence(prompt,negative)
        if positive==negative or len(positive)!=len(negative):
            raise ContractError('distinct equal-length contrastive continuations required')
        if not self._lock.acquire(blocking=False):
            raise ContractError('native model busy')
        params=();saved=None
        def objective(a,b):
            value=a+float(contrast_weight)*F.softplus(float(margin)+a-b)
            if not torch.isfinite(value):
                raise ContractError('nonfinite contrastive objective')
            return value
        def weighted_gradient(loss,coefficient):
            gradients=torch.autograd.grad(loss,params,grad_outputs=coefficient,allow_unused=False)
            if any(g.dtype!=torch.float32 or not torch.isfinite(g).all() for g in gradients):
                raise ContractError('contrastive local gradient precision or finite contract')
            return tuple(g.detach() for g in gradients)
        try:
            params=self._binding()
            saved=tuple(p.detach().clone() for p in params)
            # Fix both loss values before updating. Keep at most one suffix
            # graph alive: the wrong-target scalar is initially measured without
            # a graph, then replayed for its weighted backward pass.
            positive_loss,rp=self._loss(xp,yp,len(prompt),gradient=True)
            lp=positive_loss.detach()
            ln,rn=self._loss(xn,yn,len(prompt),gradient=False)
            ln=ln.detach()
            self._binding()
            a=lp.clone().requires_grad_(True);b=ln.clone().requires_grad_(True)
            j=objective(a,b)
            cp,cn=torch.autograd.grad(j,(a,b))
            before=j.detach()
            w=float(-cn)
            # Apply coefficients at native graph outputs, not to already
            # rounded BF16 backward results. Those operations are not equivalent.
            gp=weighted_gradient(positive_loss,cp)
            del positive_loss,j,a,b
            negative_loss,rn_replayed=self._loss(xn,yn,len(prompt),gradient=True)
            if not torch.equal(negative_loss.detach(),ln) or rn_replayed!=rn:
                raise ContractError('contrastive negative native replay mismatch')
            gn=weighted_gradient(negative_loss,cn)
            del negative_loss
            self._binding()
            if any(not torch.equal(p,v) for p,v in zip(params,saved)):
                raise ContractError('contrastive preupdate local material changed')
            gradients=tuple(a+b for a,b in zip(gp,gn))
            del gp,gn
            if any(g.dtype!=torch.float32 or not torch.isfinite(g).all() for g in gradients):
                raise ContractError('contrastive combined gradient')
            norm=math.sqrt(sum(float(g.double().square().sum()) for g in gradients))
            if not math.isfinite(norm) or norm<=0:
                raise ContractError('contrastive missing gradient')
            scale=min(1.,max_grad_norm/norm)
            with torch.no_grad():
                for p,g in zip(params,gradients):
                    p.add_(g,alpha=-float(learning_rate)*scale)
            self._binding()
            if all(torch.equal(p,old) for p,old in zip(params,saved)):
                raise ContractError('contrastive no representable update')
            ap,arp=self._loss(xp,yp,len(prompt),gradient=False)
            an,arn=self._loss(xn,yn,len(prompt),gradient=False)
            after=objective(ap,an)
            self._binding()
            return dict(loss_before=float(before),loss_after=float(after),
                positive_ce_before=float(lp),negative_ce_before=float(ln),
                positive_ce_after=float(ap),negative_ce_after=float(an),
                preference_margin_before=float(ln-lp),preference_margin_after=float(an-ap),
                gradient_norm=norm,clip_scale=scale,contrast_coefficient=w,
                contrast_weight=float(contrast_weight),margin=float(margin),
                positive_residual_before=rp,negative_residual_before=rn,
                positive_residual_after=arp,negative_residual_after=arn,
                steps=1,target_tokens=yp.numel(),negative_target_tokens=yn.numel(),
                source_parameters_updated=0,serial_gradient_passes=2,
                native_forward_passes=5,gradient_weighting='native-output-before-backward')
        except BaseException:
            if saved is not None:
                with torch.no_grad():
                    for p,old in zip(params,saved):p.copy_(old)
            raise
        finally:
            self._lock.release()
