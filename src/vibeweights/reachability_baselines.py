"""R1 preregistered frozen-feature baseline utilities; no graph solution in features.

The only graph traversal remains in the independent evaluator. All fitting
uses an explicitly supplied practice split, never calibration or held labels.
"""
import random
import torch
from .abi import ContractError
from .reachability_protocol import decode,encode
from .qwen3_fragments import _hash

RIDGE=.1
DEPTH=4
POOLING="mean-l2-v1"
ENCODER_ARMS=(("embedding-only","embedding"),("random","random"),("pretrained","pretrained"))
ARMS=("statistics","adjacency","embedding","random","pretrained","pretrained_q8","shuffled_labels")
TEST_SPLITS=("anchors","calibration","selection","holdout","length_ood","structure_ood")
GATE_SPLITS=("holdout","length_ood","structure_ood")
DATA_SHA="799009fecceb4e2643a217e76dcfab4c885718e1415924f02a5960dd32f75580"

def statistics(payload):
    """No reachability, path, closure or solution traces, only local degrees."""
    n,e,s,t=decode(payload)
    incoming=[0]*n;outgoing=[0]*n
    for u,v in e:outgoing[u]+=1;incoming[v]+=1
    return torch.tensor([n/12,len(e)/62,s/11,t/11,incoming[s]/11,outgoing[s]/11,
        incoming[t]/11,outgoing[t]/11,
        sum(x==0 for x in incoming)/n,sum(x==0 for x in outgoing)/n,
        max(incoming)/11,max(outgoing)/11],dtype=torch.float32)

def adjacency(payload):
    """Fixed size zero-padded input, linear baseline, no graph propagation."""
    n,e,s,t=decode(payload)
    x=torch.zeros(180,dtype=torch.float32)
    for u,v in e:x[12*u+v]=1.
    x[144+s]=1.;x[156+t]=1.;x[168:168+n]=1.
    return x

def relabel(payload,*,seed,graph_id):
    n,e,s,t=decode(payload);p=list(range(n))
    random.Random(int(_hash(["r1-relabel-v1",seed,graph_id])[:16],16)).shuffle(p)
    if p==list(range(n)):p=p[1:]+p[:1]
    return encode(n,[(p[u],p[v]) for u,v in e],p[s],p[t])

def fit_ridge(x,y,*,regularization=RIDGE):
    if (not isinstance(x,torch.Tensor) or x.ndim!=2 or len(x)!=48 or not 1<=x.shape[1]<=8192
        or not torch.isfinite(x).all() or type(y) not in (tuple,list) or len(y)!=48
        or any(type(v) is not int or v not in (0,1) for v in y) or sum(y)!=24 or regularization!=RIDGE):
        raise ContractError("R1 fixed ridge practice budget")
    x=x.detach().cpu().double();target=torch.tensor(y,dtype=torch.float64)*2-1
    center=x.mean(0);z=x-center
    radius=float(z.square().sum(1).mean().sqrt());gain=1/max(radius,1e-6);z=z*gain
    dual=torch.linalg.solve(z@z.T+RIDGE*torch.eye(len(z),dtype=torch.float64),target)
    w=(z.T@dual)*gain;b=-w@center
    if not torch.isfinite(w).all() or not torch.isfinite(b):raise ContractError("R1 nonfinite fit")
    return w,b

def evaluate(w,b,x):
    if x.ndim!=2 or x.shape[1]!=len(w) or not torch.isfinite(x).all():raise ContractError("R1 baseline features")
    return [int(v>0) for v in (x.double()@w+b).tolist()]

def score(rows,original,permuted,*,pair_key='graph_id'):
    if len(rows)!=len(original) or len(rows)!=len(permuted) or not rows:
        raise ContractError("R1 score case count")
    if pair_key not in ('graph_id','pair_id'):raise ContractError('R1 score pair key')
    pairs={};correct=permutation_correct=agreement=0
    for row,p,q in zip(rows,original,permuted):
        if type(p) is not int or type(q) is not int or p not in (0,1) or q not in (0,1):
            raise ContractError("R1 binary prediction")
        y=row["expected"];correct+=p==y;permutation_correct+=q==y;agreement+=p==q
        pairs.setdefault(row[pair_key],[]).append((y,p,q))
    if any(len(v)!=2 or {x[0] for x in v}!={0,1} for v in pairs.values()):
        raise ContractError("R1 graph pairing")
    return {"cases":len(rows),"graphs":len(pairs),"correct":correct,
            "both_correct_graphs":sum(all(y==p for y,p,_ in v) for v in pairs.values()),
            "relabel_correct":permutation_correct,
            "relabel_both_correct_graphs":sum(all(y==q for y,_,q in v) for v in pairs.values()),
            "relabel_prediction_agreement":agreement}
