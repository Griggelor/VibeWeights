"""Generic locally activated, recurrent latent side expert.

A bounded research participant of the existing numerical Environment.
Consumes two aligned residual vectors, emits an unverified residual proposal.
No task labels, text parsing, vocabulary heads, or central expert selector.
The recurrent state is reset for each invocation, not persistent memory.
"""
import math
import torch
from torch import nn
from torch.nn import functional as F
from .abi import ContractError
from .environment import Environment, Limits, Signal, identifier

INPUT='latent:aligned-pair'
SCOPE='global'


class AdaptiveLatentExpert(nn.Module):
    def __init__(self,expert_id,dim,*,width=128,iterations=2,max_fraction=.25):
        super().__init__()
        self.id=identifier(expert_id)
        self.topic=identifier('latent:delta:'+self.id)
        if (type(dim) is not int or not 1<=dim<=2048
                or type(width) is not int or not 1<=width<=512
                or type(iterations) is not int or not 1<=iterations<=8
                or type(max_fraction) not in (int,float) or not math.isfinite(max_fraction)
                or not 0<max_fraction<=1):
            raise ContractError('adaptive latent expert contract')
        self.dim,self.width,self.iterations,self.max_fraction=dim,width,iterations,float(max_fraction)
        self.input=nn.Linear(2*dim,width)
        self.state=nn.GRUCell(width,width)
        self.output=nn.Linear(width,dim,bias=False)
        self.gate=nn.Linear(2*dim,1)
        nn.init.zeros_(self.output.weight)

    def features(self,source,target,*,source_grad=False):
        if (not isinstance(source,torch.Tensor) or not isinstance(target,torch.Tensor)
                or source.shape!=target.shape or source.ndim!=2 or source.shape[-1]!=self.dim
                or not 1<=source.shape[0]<=256 or source.dtype!=torch.float32 or target.dtype!=torch.float32
                or source.device!=target.device or source.device!=self.input.weight.device
                or not torch.isfinite(source).all() or not torch.isfinite(target).all()):
            raise ContractError('adaptive latent input contract')
        if type(source_grad) is not bool:raise ContractError('explicit source gradient contract')
        def rms(x):return x/x.square().mean(-1,keepdim=True).clamp_min(1e-12).sqrt()
        return torch.cat((rms(source if source_grad else source.detach()),rms(target.detach())),dim=-1)

    def relevance_logits(self,source,target,*,source_grad=False):
        return self.gate(self.features(source,target,source_grad=source_grad)).squeeze(-1)

    def residual(self,source,target,*,source_grad=False):
        f=self.features(source,target,source_grad=source_grad)
        x=torch.tanh(self.input(f));state=torch.zeros_like(x)
        for _ in range(self.iterations):state=self.state(x,state)
        d=self.output(state)
        cap=target.detach().norm(dim=-1,keepdim=True)*self.max_fraction
        d=d*torch.minimum(torch.ones_like(cap),cap/d.norm(dim=-1,keepdim=True).clamp_min(1e-12))
        if not torch.isfinite(d).all():raise ContractError('adaptive latent nonfinite residual')
        return d

    def adaptive_residual(self,source,target,head,*,max_steps,diagnostic=False,oracle=None,learn=False,explore_steps=1):
        """Opt-in token-free recurrent state loop; legacy weights and forward unchanged."""
        from .latent_local_depth import run
        return run(self,source,target,head,max_steps=max_steps,diagnostic=diagnostic,oracle=oracle,learn=learn,explore_steps=explore_steps)

    def _pair(self,snapshot):
        matched=[s for s in snapshot if (s.scope,s.topic)==(SCOPE,INPUT)]
        if not matched:return None
        if len(matched)!=1 or len(matched[0].values)!=2*self.dim:
            raise ContractError('adaptive latent signal width')
        x=torch.tensor(matched[0].values,dtype=torch.float32,device=self.input.weight.device).reshape(1,-1)
        return x[:,:self.dim],x[:,self.dim:]

    @torch.no_grad()
    def relevant(self,snapshot):
        pair=self._pair(snapshot)
        return pair is not None and float(self.relevance_logits(*pair)[0])>=0.

    @torch.no_grad()
    def forward(self,snapshot):
        pair=self._pair(snapshot)
        if pair is None:raise ContractError('adaptive latent pair missing')
        return (Signal(SCOPE,self.topic,tuple(self.residual(*pair)[0].cpu().tolist())),)


@torch.no_grad()
def collect_latent(experts,source,target,*,max_fraction=.25,depth_heads=None,max_private_steps=None,source_views=None):
    """One existing Environment round, local gates, bounded additive transport.

    No semantic verification; hypotheses remain hypotheses. Technical checks
    of contribution ownership, finite shape and norm do not establish truth.
    A physical aggregate cap is not a cognitive expert-count selector.
    """
    experts=tuple(experts)
    if (not 1<=len(experts)<=64 or any(type(e) is not AdaptiveLatentExpert for e in experts)
            or len({e.id for e in experts})!=len(experts)
            or not isinstance(source,torch.Tensor) or not isinstance(target,torch.Tensor)
            or source.shape!=target.shape or source.ndim!=2 or source.shape[0]!=1
            or source.dtype!=torch.float32 or target.dtype!=torch.float32
            or source.device!=target.device or not torch.isfinite(source).all() or not torch.isfinite(target).all()
            or any(e.dim!=source.shape[-1] or e.input.weight.device!=source.device for e in experts)
            or type(max_fraction) not in (int,float) or not math.isfinite(max_fraction)
            or not 0<max_fraction<=1):
        raise ContractError('adaptive latent population contract')
    adaptive=depth_heads is not None or max_private_steps is not None
    if adaptive:
        from .latent_local_depth import LatentDepthHead
        if (type(depth_heads) is not dict or set(depth_heads)!={e.id for e in experts}
                or type(max_private_steps) is not int or not 1<=max_private_steps<=8
                or any(type(h) is not LatentDepthHead for h in depth_heads.values())):
            raise ContractError('explicit private depth heads')
        for e in experts:depth_heads[e.id].assert_live(e)
    if source_views is not None:
        if (type(source_views) is not dict or set(source_views)!={e.id for e in experts}
                or any(not isinstance(v,torch.Tensor) or v.shape!=source.shape or v.dtype!=source.dtype
                    or v.device!=source.device or not bool(torch.isfinite(v).all()) for v in source_views.values())):
            raise ContractError('exact owner-local source views')
    receipts={}
    class LocalMember:
        def __init__(self,expert):self.id=expert.id;self.expert=expert
        def pair(self,snapshot):
            pair=self.expert._pair(snapshot)
            if pair is None:return None
            return (source_views[self.id],pair[1]) if source_views is not None else pair
        def relevant(self,snapshot):
            if source_views is None:return self.expert.relevant(snapshot)
            pair=self.pair(snapshot)
            return pair is not None and float(self.expert.relevance_logits(*pair)[0])>=0.
        def forward(self,snapshot):
            pair=self.pair(snapshot)
            if pair is None:raise ContractError('adaptive latent pair missing')
            if adaptive:
                d,receipt=self.expert.adaptive_residual(*pair,depth_heads[self.id],max_steps=max_private_steps)
                if self.id in receipts:raise ContractError('duplicate local depth execution')
                receipts[self.id]=receipt
            else:d=self.expert.residual(*pair)
            return (Signal(SCOPE,self.expert.topic,tuple(d[0].cpu().tolist())),)
    participants=tuple(LocalMember(e) for e in experts) if adaptive or source_views is not None else experts
    signal=Signal(SCOPE,INPUT,tuple(torch.cat((source,target),-1)[0].cpu().tolist()))
    run=Environment(participants,{}).run([signal],(SCOPE,'latent:unverified'),
        limits=Limits(steps=len(experts),rounds=2,signals=len(experts)+1))
    if run['status']!='STAGNATION' or run['value'] is not None or run['faults']:
        raise ContractError('adaptive latent environment fault')
    mapping={e.id:e for e in experts};seen=set();total=torch.zeros_like(target)
    for h in run['hypotheses']:
        e=mapping.get(h['source'])
        if e is None or e.id in seen or h['scope']!=SCOPE or h['topic']!=e.topic or len(h['values'])!=e.dim:
            raise ContractError('adaptive latent contribution binding')
        d=torch.tensor(h['values'],dtype=torch.float32,device=target.device).reshape_as(target)
        if not torch.isfinite(d).all() or d.norm()>target.norm()*e.max_fraction+1e-5:
            raise ContractError('adaptive latent contribution bound')
        seen.add(e.id);total+=d
    total=total*torch.minimum(torch.ones_like(total[:,:1]),target.norm(dim=-1,keepdim=True)*max_fraction/
                             total.norm(dim=-1,keepdim=True).clamp_min(1e-12))
    receipt={'active':sorted(seen),'steps':run['steps'],'status':run['status'],'faults':run['faults']}
    if source_views is not None:
        from .latent_local_depth import tensor_sha
        receipt['source_views_sha256']={k:tensor_sha(v) for k,v in sorted(source_views.items())}
    if adaptive:
        if set(receipts)!=seen:raise ContractError('exact local depth participation')
        receipt.update(private_depth=receipts,recurrent_steps=sum(v['actual_recurrent_steps'] for v in receipts.values()),
                       diagnostic_shadow_steps=0,token_generation_calls=0)
    return total,receipt
