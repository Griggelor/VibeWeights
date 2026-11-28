"""Bounded learned token-latent bridge between frozen Qwen3 boundaries.

Same-source, same-width residual low-rank reference. Fit exclusively paired
training activations; no holdout labels or full-model weight transfer.
Not a universal ABI or independently discovered semantic alignment.
"""
import json
import math
import shutil
import tempfile
from pathlib import Path
import torch
from safetensors.torch import save_file,load_file
from .abi import ContractError
from .factory import digest
from .qwen3_fragments import FragmentStore,_hash,_write,_hf

CONTRACT='qwen3-latent-bridge-v1'
MAX_TRAIN_TOKENS=512
MAX_RANK=64
LOGIT_ERROR_LIMIT=.10
REPRESENTATIONS=('raw-v1','token-rms-v2','causal-rms-v2')


def _matrix(x):
    if (not isinstance(x,torch.Tensor) or x.ndim!=2 or x.dtype!=torch.float32
        or not 1<=x.shape[0]<=MAX_TRAIN_TOKENS or not 1<=x.shape[1]<=4096
        or not torch.isfinite(x).all()):
        raise ContractError('latent bridge matrix')
    return x.detach().to(device='cpu',dtype=torch.float64)


def fit_residual(x,y,*,rank=32,shuffle=False):
    """Fit a compact residual ridge map using training-only thin SVD."""
    x,y=_matrix(x),_matrix(y)
    if x.shape!=y.shape or len(x)<4 or type(rank) is not int or not 1<=rank<=MAX_RANK or type(shuffle) is not bool:
        raise ContractError('latent bridge fit contract')
    return _ridge(x,y-x,rank=rank,shuffle=shuffle)


def _ridge(x,delta,*,rank,shuffle):
    if shuffle:
        # Same inputs, rank, objective and residual distribution; deliberately
        # break the paired input/target-residual association.
        delta=delta[torch.randperm(len(delta),generator=torch.Generator().manual_seed(29))]
    xc=x-x.mean(0);dc=delta-delta.mean(0)
    u,s,vh=torch.linalg.svd(xc,full_matrices=False)
    r=min(rank,len(x)-1,x.shape[1])
    lam=max(1e-12,float(s[0]**2)*1e-4)
    left=vh[:r].T.contiguous()
    right=((s[:r]/(s[:r].square()+lam))[:,None]*(u[:,:r].T@dc)).contiguous()
    bias=delta.mean(0)-(x.mean(0)@left)@right
    out={'left':left.float(),'right':right.float(),'bias':bias.float()}
    if not all(torch.isfinite(v).all() for v in out.values()):
        raise ContractError('latent bridge nonfinite fit')
    return out,{'rank':r,'ridge':lam,'train_tokens':len(x),'shuffled_residual':shuffle}


def bridge_features(hidden,representation):
    """Causal features: no future tokens and no cross-sequence pooling."""
    if (representation not in REPRESENTATIONS or not isinstance(hidden,torch.Tensor)
        or hidden.ndim!=3 or hidden.dtype!=torch.float32
        or not 1<=hidden.shape[0]<=4 or not 1<=hidden.shape[1]<=128
        or not 1<=hidden.shape[2]<=4096 or not torch.isfinite(hidden).all()):
        raise ContractError('latent bridge feature contract')
    if representation=='raw-v1':return hidden
    # FP64 RMS avoids overflow and isolates large residual-stream norms.
    rms=hidden.double().square().mean(-1,keepdim=True).sqrt().clamp_min(1e-8)
    local=(hidden.double()/rms).float()
    if representation=='token-rms-v2':return local
    count=torch.arange(1,hidden.shape[1]+1,device=hidden.device,dtype=torch.float64)[None,:,None]
    context=(local.double().cumsum(1)/count).float()
    return torch.cat((local,context),dim=-1)


def fit_features(pairs,*,representation,rank=32,shuffle=False):
    if (representation not in REPRESENTATIONS or type(rank) is not int or not 1<=rank<=MAX_RANK
        or type(shuffle) is not bool or not pairs or len(pairs)>64):
        raise ContractError('latent bridge feature fit contract')
    features=[];deltas=[];width=None
    for x,y in pairs:
        if (not isinstance(x,torch.Tensor) or not isinstance(y,torch.Tensor)
            or x.shape!=y.shape or x.ndim!=3 or x.shape[0]!=1):
            raise ContractError('latent bridge paired feature shape')
        a,b=_matrix(x[0]),_matrix(y[0])
        if width is None:width=a.shape[-1]
        if a.shape[-1]!=width:raise ContractError('latent bridge feature width')
        features.append(bridge_features(x,representation)[0].double().cpu())
        deltas.append(b-a)
    f=torch.cat(features);d=torch.cat(deltas)
    if not 4<=len(f)<=MAX_TRAIN_TOKENS:raise ContractError('latent bridge feature token budget')
    tensors,stats=_ridge(f,d,rank=rank,shuffle=shuffle)
    stats['representation']=representation
    stats['feature_width']=f.shape[1]
    return tensors,stats


def apply_bridge(hidden,tensors,*,representation='raw-v1'):
    if (not isinstance(hidden,torch.Tensor) or hidden.ndim!=3 or hidden.dtype!=torch.float32
        or not 1<=hidden.shape[0]<=4 or not 1<=hidden.shape[1]<=128
        or set(tensors)!={'left','right','bias'} or not torch.isfinite(hidden).all()):
        raise ContractError('latent bridge input')
    left,right,bias=(tensors[k] for k in ('left','right','bias'))
    features=bridge_features(hidden,representation)
    width=hidden.shape[-1]
    if (left.ndim!=2 or not 1<=left.shape[1]<=MAX_RANK or left.shape[0]!=features.shape[-1]
        or right.shape!=(left.shape[1],width) or bias.shape!=(width,)
        or any(v.dtype!=torch.float32 or not torch.isfinite(v).all() for v in (left,right,bias))):
        raise ContractError('latent bridge tensor shape')
    left,right,bias=(v.to(hidden.device) for v in (left,right,bias))
    result=hidden+(features@left)@right+bias
    if not torch.isfinite(result).all():raise ContractError('latent bridge nonfinite result')
    return result


def _binding(store,source_stop,target_start):
    if (not isinstance(store,FragmentStore) or type(source_stop) is not int or type(target_start) is not int
        or not 1<=source_stop<target_start<store.config.num_hidden_layers):
        raise ContractError('latent bridge boundary')
    return {'store_sha256':_hash(store.manifest),'source_stop':source_stop,
            'target_start':target_start,'width':store.config.hidden_size,
            'source_blocks':[b['sha256'] for b in store.manifest['blocks'][:source_stop]],
            'reference_gap_blocks':[b['sha256'] for b in store.manifest['blocks'][source_stop:target_start]],
            'target_blocks':[b['sha256'] for b in store.manifest['blocks'][target_start:]],
            'embedding_sha256':store.manifest['embedding']['sha256'],
            'norm_sha256':store.manifest['norm']['sha256']}


def _cases(store,cases):
    if type(cases) not in (tuple,list) or not 4<=len(cases)<=64:
        raise ContractError('latent bridge case count')
    result=[]
    for x in cases:
        if (type(x) not in (tuple,list) or not 1<=len(x)<=min(store.max_tokens,store.config.max_position_embeddings)
            or any(type(t) is not int or not 0<=t<store.config.vocab_size for t in x)):
            raise ContractError('latent bridge tokens')
        result.append(tuple(x))
    if len(set(result))!=len(result) or sum(map(len,result))>MAX_TRAIN_TOKENS:
        raise ContractError('latent bridge distinct case/token budget')
    return result


def _relative(actual,expected):
    a,b=actual.double(),expected.double()
    return float((a-b).norm()/b.norm().clamp_min(1e-12))


def _gate(rows,identity):
    # Predeclared strict gate: every held-out final-token argmax must match,
    # every logit error <=10%, every boundary error improves over identity.
    return bool(rows and len(rows)==len(identity) and all(
        a['last_argmax_equal'] and a['logit_relative_error']<=LOGIT_ERROR_LIMIT
        and a['boundary_relative_error']<b['boundary_relative_error']
        for a,b in zip(rows,identity)))


@torch.inference_mode()
def fit_bridge_experiment(store,source_stop,target_start,training,holdout,*,output,rank=32,representation='raw-v1'):
    if representation not in REPRESENTATIONS:raise ContractError('latent bridge representation')
    binding=_binding(store,source_stop,target_start)
    train=_cases(store,training);held=_cases(store,holdout)
    if set(train)&set(held):raise ContractError('latent bridge disjoint inputs')
    output=Path(output).resolve()
    if output.exists():raise ContractError('latent bridge output exists')
    embed=store._load(store.manifest['embedding'])['weight'].to(store.device,dtype=torch.float32)
    source=store.load_span(0,source_stop)
    gap=store.load_span(source_stop,target_start)
    def pair(tokens):
        x=source.forward(torch.nn.functional.embedding(torch.tensor([tokens],device=store.device),embed))
        return x.cpu(),gap.forward(x).cpu()
    tp=[pair(x) for x in train]
    hp=[pair(x) for x in held]
    xx=torch.cat([x[0] for x,_ in tp]);yy=torch.cat([y[0] for _,y in tp])
    if representation=='raw-v1':
        fitted,fit=fit_residual(xx,yy,rank=rank)
        shuffled,control=fit_residual(xx,yy,rank=rank,shuffle=True)
    else:
        fitted,fit=fit_features(tp,representation=representation,rank=rank)
        shuffled,control=fit_features(tp,representation=representation,rank=rank,shuffle=True)
    del gap,source,tp
    suffix=store.load_span(target_start,store.config.num_hidden_layers)
    _,_,_,_,Norm=_hf()
    norm=Norm(store.config.hidden_size,eps=store.config.rms_norm_eps)
    norm.load_state_dict(store._load(store.manifest['norm']),strict=True)
    norm=norm.to(store.device,dtype=torch.float32).eval().requires_grad_(False)
    def logits(h):
        # Only final-token logits; avoid retaining full T×vocab matrices.
        return torch.nn.functional.linear(norm(suffix.forward(h.to(store.device))[:,-1,:]),embed).cpu()
    arms={'identity':[],'learned':[],'shuffled':[]}
    for tokens,(x,y) in zip(held,hp):
        expected=logits(y)
        for name,candidate in [('identity',x),('learned',apply_bridge(x,fitted,representation=representation)),('shuffled',apply_bridge(x,shuffled,representation=representation))]:
            actual=logits(candidate)
            arms[name].append({'tokens':len(tokens),'boundary_relative_error':_relative(candidate,y),
                'logit_relative_error':_relative(actual,expected),
                'last_argmax_equal':bool(torch.equal(actual.argmax(-1),expected.argmax(-1))),
                'expected_argmax':int(expected.argmax(-1).item()),'actual_argmax':int(actual.argmax(-1).item())})
    passed=_gate(arms['learned'],arms['identity'])
    report={'arms':arms,'passed':passed,'admitted':passed,
        'gate':{'all_last_argmax_equal':True,'max_logit_relative_error':LOGIT_ERROR_LIMIT,
                'all_boundary_errors_improve_identity':True},
        'training_sha256':_hash(train),'holdout_sha256':_hash(held),'training_cases':len(train),
        'holdout_cases':len(held),'fit':fit,'shuffled_fit':control}
    output.parent.mkdir(parents=True,exist_ok=True)
    stage=Path(tempfile.mkdtemp(prefix='.latent-bridge-',dir=output.parent))
    try:
        path=stage/'bridge.safetensors';save_file(fitted,str(path),metadata={'contract':CONTRACT})
        m={'contract':CONTRACT,'binding':binding,'rank':fit['rank'],
           'parameters':sum(v.numel() for v in fitted.values()),'artifact_sha256':digest(path),
           'artifact_bytes':path.stat().st_size,'report':report,'torch':str(torch.__version__)}
        if representation!='raw-v1':m['representation']=representation
        _write(stage/'manifest.json',{'manifest':m,'sha256':_hash(m)})
        stage.rename(output)
        return m
    finally:
        if stage.exists():shutil.rmtree(stage)


class LatentBridge:
    """Load an independently admitted bridge, bound to exact source/target."""
    def __init__(self,store,source_stop,target_start,root):
        self.binding=_binding(store,source_stop,target_start)
        root=Path(root);env=json.loads((root/'manifest.json').read_text(encoding='utf-8'));m=env['manifest']
        if (_hash(m)!=env['sha256'] or m['contract']!=CONTRACT or m['binding']!=self.binding):
            raise ContractError('latent bridge manifest/boundary integrity')
        self.representation=m.get('representation','raw-v1')
        if self.representation not in REPRESENTATIONS:raise ContractError('latent bridge representation')
        r=m['report']
        if self.representation!='raw-v1' and r['fit'].get('representation')!=self.representation:
            raise ContractError('latent bridge representation binding')
        if 'training_policy' in m and (m['training_policy']!='receiver-loss-v1'
            or self.representation!='token-rms-v2' or r.get('receiver_fit',{}).get('contract')!=m['training_policy']
            or r.get('original_receiver_parameters_frozen') is not True):
            raise ContractError('latent bridge receiver policy binding')
        if r['admitted'] is not True or r['passed'] is not True or not _gate(r['arms']['learned'],r['arms']['identity']):
            raise ContractError('latent bridge not admitted')
        path=root/'bridge.safetensors'
        if path.stat().st_size!=m['artifact_bytes'] or path.stat().st_size>4*4096*(3*MAX_RANK+1)+65536 or digest(path)!=m['artifact_sha256']:
            raise ContractError('latent bridge artifact integrity')
        t=load_file(str(path));width=self.binding['width'];rank=m['rank']
        if type(rank) is not int or not 1<=rank<=MAX_RANK or set(t)!={'left','right','bias'}:
            raise ContractError('latent bridge tensor contract')
        features=width*(2 if self.representation=='causal-rms-v2' else 1)
        shapes={'left':(features,rank),'right':(rank,width),'bias':(width,)}
        if any(t[k].shape!=shape or t[k].dtype!=torch.float32 or not torch.isfinite(t[k]).all() for k,shape in shapes.items()):
            raise ContractError('latent bridge tensor contract')
        if sum(v.numel() for v in t.values())!=m['parameters']:raise ContractError('latent bridge parameter count')
        self.tensors=t;self.manifest=m;self.manifest_sha256=env['sha256']
        self._tensor_sha=_hash({k:v.tolist() for k,v in sorted(t.items())})

    def assert_live(self):
        if (_hash(self.manifest)!=self.manifest_sha256 or self.manifest['binding']!=self.binding
            or self.manifest.get('representation','raw-v1')!=self.representation):
            raise ContractError('latent bridge manifest changed')
        if _hash({k:v.tolist() for k,v in sorted(self.tensors.items())})!=self._tensor_sha:
            raise ContractError('latent bridge tensors changed')

    @torch.inference_mode()
    def forward(self,hidden):
        self.assert_live()
        return apply_bridge(hidden,self.tensors,representation=self.representation)
