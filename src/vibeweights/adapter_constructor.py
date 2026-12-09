"""Learned local adapter-construction proposals, not a cognitive router.

The constructor predicts costs from bounded *practice* diagnostics, not
model identities or held outcomes. Its action is an unverified proposal.
A separate trusted evaluator must qualify any trained candidate.
"""
import math
import torch
from torch import nn
from .abi import ContractError
from .environment import Environment,Limits,Signal,identifier
from .latent_port import ResidualAdapter

ACTIONS=('skip','raw8','raw32','rms32')
FEATURES=8
SCOPE='global'
REQUEST='adapter:practice-diagnostics'
RESULT='adapter:construction-proposal'


def make_candidate(action,source_dim,target_dim):
    if action not in ACTIONS or action=='skip':raise ContractError('construction action')
    rank=8 if action=='raw8' else 32
    return ResidualAdapter(source_dim,target_dim,rank,max_fraction=.5)


def candidate_residual(action,adapter,source,target):
    if action=='skip':
        if adapter is not None:raise ContractError('skip has no adapter')
        return torch.zeros_like(target)
    if action not in ACTIONS or not isinstance(adapter,ResidualAdapter):
        raise ContractError('candidate residual')
    if action=='rms32':
        rms=source.detach().square().mean(-1,keepdim=True).clamp_min(1e-12).sqrt()
        ref=target.detach().square().mean(-1,keepdim=True).clamp_min(1e-12).sqrt()
        source=source.detach()/rms*ref
    return adapter.residual(source,target)


def signature(pairs):
    """Eight bounded aggregate statistics from allowed training pairs only.

    pairs: (earlier residual, later pre-state, desired residual), 3-D,
    same width for this first diagnostic experiment; no arbitrary token ABI.
    """
    pairs=tuple(pairs)
    if not 1<=len(pairs)<=64:raise ContractError('construction practice count')
    stats=[]
    for s,p,d in pairs:
        if (not all(isinstance(x,torch.Tensor) and x.ndim==3 and x.dtype==torch.float32
                    and torch.isfinite(x).all() for x in (s,p,d))
                or s.shape!=p.shape or d.shape!=p.shape
                or not 1<=s.shape[0]<=4 or not 1<=s.shape[1]<=128 or not 1<=s.shape[2]<=4096):
            raise ContractError('construction diagnostic tensors')
        s,p,d=(x.detach().double().flatten(0,1) for x in (s,p,d))
        def rms(x):return x.square().mean().sqrt()
        def cos(a,b):return float((a*b).sum()/(a.norm()*b.norm()).clamp_min(1e-12))
        sr,pr,dr=(float(rms(x)) for x in (s,p,d))
        stats.append([math.tanh(math.log1p(sr)),math.tanh(math.log1p(pr)),
            math.tanh(math.log1p(dr)),math.tanh(sr/max(pr,1e-12)),
            math.tanh(dr/max(pr,1e-12)),cos(s,d),cos(p,d),
            float((d.norm(dim=-1)<=1e-12).double().mean())])
    result=tuple(sum(row[i] for row in stats)/len(stats) for i in range(FEATURES))
    if any(not math.isfinite(x) or abs(x)>1.000001 for x in result):raise ContractError('construction features')
    return result


class AdapterConstructor(nn.Module):
    """A local trainable participant of the existing Environment."""
    def __init__(self,expert_id='adapter-constructor'):
        super().__init__();self.id=identifier(expert_id)
        self.network=nn.Sequential(nn.Linear(FEATURES,16),nn.Tanh(),nn.Linear(16,len(ACTIONS)))

    def costs(self,features):
        if (not isinstance(features,torch.Tensor) or features.ndim!=2
            or not 1<=features.shape[0]<=128 or features.shape[1]!=FEATURES
            or features.dtype!=torch.float32 or not torch.isfinite(features).all()
            or (features.abs()>1.000001).any()):
            raise ContractError('construction cost features')
        return self.network(features.detach())

    def _request(self,snapshot):
        items=[s for s in snapshot if (s.scope,s.topic)==(SCOPE,REQUEST)]
        if not items:return None
        if len(items)!=1 or len(items[0].values)!=FEATURES+len(ACTIONS):
            raise ContractError('construction request')
        f=items[0].values[:FEATURES];eligible=items[0].values[FEATURES:]
        if any(type(x) is not int or x not in (0,1) for x in eligible) or eligible[0]!=1:
            raise ContractError('construction authorization')
        x=torch.tensor([f],dtype=torch.float32,device=self.network[0].weight.device)
        return x,eligible

    @torch.no_grad()
    def relevant(self,snapshot):return self._request(snapshot) is not None

    @torch.no_grad()
    def forward(self,snapshot):
        request=self._request(snapshot)
        if request is None:raise ContractError('construction request missing')
        x,eligible=request;scores=self.costs(x)[0]
        if not torch.isfinite(scores).all():raise ContractError('construction costs nonfinite')
        allowed=[i for i,v in enumerate(eligible) if v]
        chosen=min(allowed,key=lambda i:(float(scores[i]),i))
        return (Signal(SCOPE,RESULT,(chosen,)),)


def propose(constructor,features,*,allowed=ACTIONS):
    if type(constructor) is not AdapterConstructor or type(features) is not tuple or len(features)!=FEATURES:
        raise ContractError('construction proposer')
    allowed=tuple(allowed)
    if 'skip' not in allowed or len(set(allowed))!=len(allowed) or any(x not in ACTIONS for x in allowed):
        raise ContractError('construction allowed actions')
    req=Signal(SCOPE,REQUEST,features+tuple(int(a in allowed) for a in ACTIONS))
    result=Environment([constructor],{}).run([req],(SCOPE,RESULT),limits=Limits(steps=1,rounds=2,signals=2))
    if result['faults'] or result['status']!='STAGNATION' or result['value'] is not None or len(result['hypotheses'])!=1:
        raise ContractError('construction proposal fault')
    h=result['hypotheses'][0]
    if h['scope']!=SCOPE or h['topic']!=RESULT or h['source']!=constructor.id or len(h['values'])!=1:
        raise ContractError('construction proposal binding')
    i=h['values'][0]
    if type(i) is not int or not 0<=i<len(ACTIONS) or ACTIONS[i] not in allowed:
        raise ContractError('construction proposal outside policy')
    return {'action':ACTIONS[i],'verified':False,'proposer':constructor.id,'features':features,'allowed':allowed}
