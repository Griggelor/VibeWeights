"""Local recurrent expert with learned causal-prefix attention.

The host provides actual native prefix states and a current target state;
no token identities, task labels, or answer-specific output head at inference.
The existing Environment transports bounded immutable numeric vectors.
"""
import math
import torch
from torch import nn
from .abi import ContractError
from .environment import Environment, Limits, Signal, identifier

SCOPE='global'
PREFIX='latent:prefix:'
TARGET='latent:current'
MAX_TOKENS=128


class SpanLatentExpert(nn.Module):
    def __init__(self,expert_id,dim,*,width=128,iterations=2,max_fraction=.25):
        super().__init__()
        self.id=identifier(expert_id)
        self.topic=identifier('latent:span-delta:'+self.id)
        if (type(dim) is not int or not 1<=dim<=4096 or type(width) is not int or not 1<=width<=512
                or type(iterations) is not int or not 1<=iterations<=8
                or type(max_fraction) not in (int,float) or not math.isfinite(max_fraction)
                or not 0<max_fraction<=1):
            raise ContractError('span expert dimensions')
        self.dim,self.width,self.iterations,self.max_fraction=dim,width,iterations,float(max_fraction)
        self.key=nn.Linear(dim,width,bias=False)
        self.value=nn.Linear(dim,width,bias=False)
        self.query=nn.Linear(dim,width,bias=False)
        self.recurrent=nn.GRUCell(2*width,width)
        self.gate=nn.Linear(2*width,1)
        self.output=nn.Linear(width,dim,bias=False)
        nn.init.zeros_(self.output.weight)

    def evaluate(self,prefix,current,mask=None):
        if (not isinstance(prefix,torch.Tensor) or not isinstance(current,torch.Tensor)
                or prefix.ndim!=3 or current.ndim!=2 or prefix.shape[0]!=current.shape[0]
                or prefix.shape[-1]!=self.dim or current.shape[-1]!=self.dim
                or not 1<=prefix.shape[0]<=32 or not 1<=prefix.shape[1]<=MAX_TOKENS
                or prefix.dtype!=torch.float32 or current.dtype!=torch.float32
                or prefix.device!=current.device or prefix.device!=self.key.weight.device
                or not torch.isfinite(prefix).all() or not torch.isfinite(current).all()):
            raise ContractError('span expert input')
        if mask is None:mask=torch.ones(prefix.shape[:2],dtype=torch.bool,device=prefix.device)
        if (not isinstance(mask,torch.Tensor) or mask.dtype!=torch.bool or mask.shape!=prefix.shape[:2]
                or mask.device!=prefix.device or not mask.any(1).all()):
            raise ContractError('span expert mask')
        # The input prefix is already causal; no future token may be supplied.
        # FP64 RMS avoids overflow on finite FP32 inputs.
        def norm(x):
            z=x.detach().double()
            return (z/z.square().mean(-1,keepdim=True).clamp_min(1e-12).sqrt()).float()
        keys=self.key(norm(prefix));values=self.value(norm(prefix))
        query=self.query(norm(current));state=torch.zeros_like(query)
        for _ in range(self.iterations):
            scores=((query+state)[:,None,:]*keys).sum(-1)/math.sqrt(self.width)
            attn=scores.masked_fill(~mask,float('-inf')).softmax(-1)
            context=(attn[...,None]*values).sum(1)
            features=torch.cat((query,context),-1)
            state=self.recurrent(features,state)
        relevance=self.gate(features).squeeze(-1)
        delta=self.output(state)
        cap=current.detach().norm(dim=-1,keepdim=True)*self.max_fraction
        delta=delta*torch.minimum(torch.ones_like(cap),cap/delta.norm(dim=-1,keepdim=True).clamp_min(1e-12))
        if not torch.isfinite(delta).all() or not torch.isfinite(relevance).all():
            raise ContractError('span expert nonfinite')
        return relevance,delta,attn

    def _frame(self,snapshot):
        ts=[s for s in snapshot if s.scope==SCOPE and s.topic==TARGET]
        ps=sorted((s for s in snapshot if s.scope==SCOPE and s.topic.startswith(PREFIX)),key=lambda s:s.topic)
        if not ts and not ps:return None
        if (len(ts)!=1 or not 1<=len(ps)<=MAX_TOKENS or
            any(s.topic!=PREFIX+f'{i:03d}' for i,s in enumerate(ps)) or
            any(len(s.values)!=self.dim for s in [*ps,*ts])):
            raise ContractError('span frame binding')
        device=self.key.weight.device
        return (torch.tensor([s.values for s in ps],dtype=torch.float32,device=device)[None],
                torch.tensor([ts[0].values],dtype=torch.float32,device=device))

    @torch.no_grad()
    def relevant(self,snapshot):
        frame=self._frame(snapshot)
        return frame is not None and float(self.evaluate(*frame)[0][0])>=0.

    @torch.no_grad()
    def forward(self,snapshot):
        frame=self._frame(snapshot)
        if frame is None:raise ContractError('span frame missing')
        _,d,_=self.evaluate(*frame)
        return (Signal(SCOPE,self.topic,tuple(d[0].cpu().tolist())),)


@torch.no_grad()
def collect_span(experts,prefix,current,*,max_fraction=.25):
    experts=tuple(experts)
    if (not 1<=len(experts)<=64 or any(type(e) not in (SpanLatentExpert,UtilitySpanExpert) for e in experts)
        or len({e.id for e in experts})!=len(experts)
        or not isinstance(prefix,torch.Tensor) or not isinstance(current,torch.Tensor)
        or prefix.ndim!=3 or prefix.shape[0]!=1 or not 1<=prefix.shape[1]<=MAX_TOKENS
        or current.shape!=(1,prefix.shape[-1]) or prefix.dtype!=torch.float32 or current.dtype!=torch.float32
        or prefix.device!=current.device or not torch.isfinite(prefix).all() or not torch.isfinite(current).all()
        or any(e.dim!=current.shape[-1] or e.key.weight.device!=current.device for e in experts)
        or type(max_fraction) not in (int,float) or not math.isfinite(max_fraction) or not 0<max_fraction<=1):
        raise ContractError('span collection contract')
    signals=[Signal(SCOPE,PREFIX+f'{i:03d}',tuple(t.tolist())) for i,t in enumerate(prefix[0].cpu())]
    signals.append(Signal(SCOPE,TARGET,tuple(current[0].cpu().tolist())))
    run=Environment(experts,{}).run(signals,(SCOPE,'latent:unverified'),
        limits=Limits(steps=len(experts),rounds=2,signals=len(signals)+len(experts)))
    if run['status']!='STAGNATION' or run['value'] is not None or run['faults']:
        raise ContractError('span environment fault')
    mapping={e.id:e for e in experts};seen=set();total=torch.zeros_like(current)
    for h in run['hypotheses']:
        e=mapping.get(h['source'])
        if e is None or e.id in seen or h['scope']!=SCOPE or h['topic']!=e.topic or len(h['values'])!=e.dim:
            raise ContractError('span contribution binding')
        d=torch.tensor(h['values'],dtype=torch.float32,device=current.device).reshape_as(current)
        if not torch.isfinite(d).all() or d.norm()>current.norm()*e.max_fraction+1e-5:
            raise ContractError('span contribution norm')
        total+=d;seen.add(e.id)
    total*=torch.minimum(torch.ones_like(total[:,:1]),current.norm(dim=-1,keepdim=True)*max_fraction/
                          total.norm(dim=-1,keepdim=True).clamp_min(1e-12))
    return total,{'active':sorted(seen),'steps':run['steps'],'status':run['status'],'prefix_tokens':prefix.shape[1]}


class LocalUtilityGate(nn.Module):
    """Independent learned activation, using only native causal states.

    Frozen expert competence and its original gate stay untouched. Score
    predicts utility from practice interventions, not a global router.
    """
    def __init__(self,dim,width=48):
        super().__init__()
        if type(dim) is not int or not 1<=dim<=4096 or type(width) is not int or not 1<=width<=128:
            raise ContractError('utility gate dimensions')
        self.dim,self.width=dim,width
        self.key=nn.Linear(dim,width,bias=False)
        self.value=nn.Linear(dim,width,bias=False)
        self.query=nn.Linear(dim,width,bias=False)
        self.readout=nn.Sequential(nn.Linear(2*width,width),nn.Tanh(),nn.Linear(width,1))

    def forward(self,prefix,current,mask=None):
        if (not isinstance(prefix,torch.Tensor) or not isinstance(current,torch.Tensor)
            or prefix.ndim!=3 or current.shape!=(prefix.shape[0],self.dim)
            or prefix.shape[-1]!=self.dim or not 1<=prefix.shape[0]<=32
            or not 1<=prefix.shape[1]<=MAX_TOKENS or prefix.dtype!=torch.float32
            or current.dtype!=torch.float32 or prefix.device!=current.device
            or prefix.device!=self.key.weight.device
            or not torch.isfinite(prefix).all() or not torch.isfinite(current).all()):
            raise ContractError('utility gate inputs')
        if mask is None:mask=torch.ones(prefix.shape[:2],dtype=torch.bool,device=prefix.device)
        if (not isinstance(mask,torch.Tensor) or mask.dtype!=torch.bool or mask.shape!=prefix.shape[:2]
            or mask.device!=prefix.device or not mask.any(1).all()):
            raise ContractError('utility gate mask')
        def norm(x):
            z=x.detach().double()
            return (z/z.square().mean(-1,keepdim=True).clamp_min(1e-12).sqrt()).float()
        p=norm(prefix);q=self.query(norm(current))
        a=((self.key(p)*q[:,None]).sum(-1)/math.sqrt(self.width)).masked_fill(~mask,float('-inf')).softmax(-1)
        v=(a[...,None]*self.value(p)).sum(1)
        score=self.readout(torch.cat((q,v),-1)).squeeze(-1)
        if not torch.isfinite(score).all():raise ContractError('utility gate nonfinite')
        return score


class UtilitySpanExpert(nn.Module):
    """Local gate wrapper around an immutable existing span expert."""
    def __init__(self,expert,gate,*,threshold=0.):
        super().__init__()
        if (type(expert) is not SpanLatentExpert or type(gate) is not LocalUtilityGate
            or gate.dim!=expert.dim or gate.key.weight.device!=expert.key.weight.device
            or any(p.requires_grad for p in expert.parameters())
            or type(threshold) not in (int,float) or not math.isfinite(threshold)):
            raise ContractError('utility expert binding')
        self.expert,self.gate,self.threshold=expert,gate,float(threshold)
        self.id,self.topic,self.dim,self.max_fraction=expert.id,expert.topic,expert.dim,expert.max_fraction

    @property
    def key(self):return self.expert.key

    @torch.no_grad()
    def relevant(self,snapshot):
        frame=self.expert._frame(snapshot)
        return frame is not None and float(self.gate(*frame)[0])>=self.threshold

    @torch.no_grad()
    def forward(self,snapshot):return self.expert.forward(snapshot)
