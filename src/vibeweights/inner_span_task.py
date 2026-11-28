"""Learn input and output adapters for a non-prefix frozen block group.

The training labels come only from verified usage receipts. No skipped-block
activation targets or downstream teacher logits. Same-source bounded binary
reference; not universal assimilation or autonomous competency selection.
"""
import json
import shutil
import tempfile
from pathlib import Path
import torch
from safetensors.torch import save_file,load_file
from .abi import ContractError
from .environment import identifier
from .factory import digest
from .qwen3_fragments import FragmentStore,DecoderSpan,_hf,_hash,_write
from .fragment_adapters import FrozenPrefix,pool_latent,_cases,_fit,_evaluate,condition_training,fold_conditioning
from .latent_bridge import apply_bridge,bridge_features
from .usage_adapters import validate_usage

CONTRACT='inner-span-task-v1'
REPRESENTATION='token-rms-v2'


class InnerSpan:
    def __init__(self,source,start,stop,*,mode='pretrained',receiver_store=None):
        if not isinstance(source,FrozenPrefix) or source.mode!='pretrained':
            raise ContractError('inner span source contract')
        store=source.store if receiver_store is None else receiver_store
        if not isinstance(store,FragmentStore) or store.device!=source.store.device:
            raise ContractError('inner span receiver store/device')
        cross=_hash(store.manifest)!=_hash(source.store.manifest)
        if (type(start) is not int or type(stop) is not int
            or not 0<=start<stop<=store.config.num_hidden_layers
            or (not cross and not source.stop<start)
            or mode not in ('pretrained','random','bypass')):
            raise ContractError('inner span contract')
        self.source=source;self.store=store;self.mode=mode;self.span=None
        self.source_width=source.store.config.hidden_size
        self.target_width=store.config.hidden_size
        self.source_sha=_hash(source.store.manifest);self.receiver_sha=_hash(store.manifest)
        if mode=='pretrained':self.span=self.store.load_span(start,stop)
        elif mode=='random':
            _,_,Layer,_,_=_hf()
            layers=[]
            with torch.random.fork_rng(devices=[]):
                torch.manual_seed(29)
                for i in range(start,stop):
                    layer=Layer(self.store.config,i)
                    with torch.no_grad():
                        for m in layer.modules():
                            if isinstance(m,torch.nn.Linear):
                                m.weight.normal_(0,self.store.config.initializer_range)
                                if m.bias is not None:m.bias.zero_()
                    layers.append(layer.to(self.store.device,dtype=torch.float32).eval().requires_grad_(False))
            self.span=DecoderSpan(self.store.config,layers,start,stop,self.store.device,self.store.max_tokens)
        self.ref={'contract':CONTRACT,'source':source.ref,'receiver_start':start,'receiver_stop':stop,
                  'mode':mode,'receiver_blocks':[v['sha256'] for v in self.store.manifest['blocks'][start:stop]]
                  if mode=='pretrained' else [],'random_seed':29 if mode=='random' else None,
                  'representation':REPRESENTATION,'pooling':'token-l2-mean-v1'}
        if cross:
            self.ref.update(receiver_store_sha256=self.receiver_sha,source_width=self.source_width,
                receiver_width=self.target_width,input_anchor='truncate-pad-v1' if self.source_width!=self.target_width else 'identity-v1')
        self.core_bytes=0 if self.span is None else sum(p.numel()*p.element_size() for layer in self.span.layers for p in layer.parameters())

    def tokens(self,tokens):
        tokens=self.source.tokens(tokens)
        if len(tokens)>min(self.store.max_tokens,self.store.config.max_position_embeddings):
            raise ContractError('inner span receiver token bound')
        return tokens

    def latent(self,tokens):
        tokens=self.tokens(tokens)
        with torch.inference_mode():
            h=self.source.span.forward(torch.nn.functional.embedding(
                torch.tensor([tokens],device=self.store.device),self.source.embedding))
        return h.clone()

    def features(self,h,t):
        transformed=adapt_latent(h,{k:t[k] for k in ('left','right','bias')},target_width=self.target_width)
        if self.span is not None:
            transformed=(self.span.forward_grad(transformed) if transformed.requires_grad and torch.is_grad_enabled()
                         else self.span.forward(transformed).clone())
        return pool_latent(transformed,'token-l2-mean-v1')

    def score(self,h,t):return self.features(h,t)@t['w']+t['b']


def adapt_latent(h,t,*,target_width):
    """Fixed dimension anchor plus learned residual, never a semantic alignment guarantee."""
    if type(target_width) is not int or not 1<=target_width<=4096:
        raise ContractError('inner adapter target width')
    f=bridge_features(h,REPRESENTATION)
    width=h.shape[-1]
    if width==target_width:return apply_bridge(h,t,representation=REPRESENTATION)
    if set(t)!={'left','right','bias'}:raise ContractError('inner rectangular adapter keys')
    l,r,b=(t[k] for k in ('left','right','bias'))
    if (l.ndim!=2 or l.shape[0]!=width or not 1<=l.shape[1]<=32
        or r.shape!=(l.shape[1],target_width) or b.shape!=(target_width,)
        or any(v.dtype!=torch.float32 or not torch.isfinite(v).all() for v in (l,r,b))):
        raise ContractError('inner rectangular adapter shape')
    anchor=(h[...,:target_width] if width>=target_width else
            torch.nn.functional.pad(h,(0,target_width-width)))
    result=anchor+(f@l.to(h.device))@r.to(h.device)+b.to(h.device)
    if not torch.isfinite(result).all():raise ContractError('inner rectangular adapter nonfinite')
    return result


def _tensor_shapes(source_width,target_width,rank):
    return {'left':(source_width,rank),'right':(rank,target_width),'bias':(target_width,),
            'w':(target_width,),'b':(1,)}


def _validate_tensors(t,source_width,target_width,rank):
    if (type(rank) is not int or not 1<=rank<=32 or set(t)!=set(_tensor_shapes(source_width,target_width,rank))
        or any(tuple(t[k].shape)!=shape or t[k].dtype!=torch.float32 or not torch.isfinite(t[k]).all()
               for k,shape in _tensor_shapes(source_width,target_width,rank).items())):
        raise ContractError('inner adapter tensor contract')


def _eval(core,latents,labels,t):
    with torch.no_grad():
        scores=torch.cat([core.score(h,t).cpu() for h in latents])
    pred=(scores>0).long();y=torch.tensor(labels)
    return {'cases':len(y),'passed':int((pred==y).sum()),'expected':y.tolist(),
            'predictions':pred.tolist(),'scores':scores.tolist()}


def fit_inner_experiment(core,cooperation,proof,holdout,*,holdout_oracle,output,rank=16,epochs=3,adapt_input=True,calibration_proof=None):
    if not isinstance(core,InnerSpan) or type(adapt_input) is not bool:
        raise ContractError('inner adapter fit contract')
    identifier(holdout_oracle)
    train=_cases(core,validate_usage(cooperation,proof))
    calibration=calibration_proof is not None
    if calibration:
        if (holdout is not None or holdout_oracle!=proof['oracle_id']
            or any(calibration_proof.get(k)!=proof[k] for k in ('session','oracle_id','port'))):
            raise ContractError('inner adapter calibration source')
        held=_cases(core,validate_usage(cooperation,calibration_proof))
    else:held=_cases(core,holdout)
    if (not calibration and holdout_oracle==proof['oracle_id']) or set(x for x,_ in train)&set(x for x,_ in held):
        raise ContractError('inner adapter independent holdout')
    if (type(rank) is not int or not 1<=rank<=32 or type(epochs) is not int or not 1<=epochs<=4
        or len(train)*epochs>128 or sum(len(x) for x,_ in train)>512 or sum(len(x) for x,_ in held)>512
        or torch.is_inference_mode_enabled()):
        raise ContractError('inner adapter training budget')
    output=Path(output).resolve()
    if output.exists():raise ContractError('inner adapter output exists')
    sw,tw=core.source_width,core.target_width;device=core.store.device
    rng=torch.Generator().manual_seed(7)
    t={'left':(torch.randn(sw,rank,generator=rng)/sw**.5).to(device),
       'right':torch.zeros(rank,tw,device=device),'bias':torch.zeros(tw,device=device)}
    x=[core.latent(v) for v,_ in train];labels=[y for _,y in train]
    with torch.no_grad():
        f=torch.stack([core.features(h,t).cpu() for h in x])
    normalized,center,gain,conditioning=condition_training(f,'train-centered-radius-v1')
    w,b,initial_fit=_fit(normalized,torch.tensor(labels),64,regularization=.001)
    w,b=fold_conditioning(w,b,center,gain);t.update(w=w.to(device),b=b.to(device))
    initial=_eval(core,x,labels,t)
    params={k:torch.nn.Parameter(v.detach().clone(),requires_grad=adapt_input or k in ('w','b')) for k,v in t.items()}
    active=[v for v in params.values() if v.requires_grad]
    opt=torch.optim.AdamW(active,lr=.001,weight_decay=0.)
    losses=[]
    for epoch in range(epochs):
        for i in torch.randperm(len(x),generator=rng).tolist():
            opt.zero_grad(set_to_none=True)
            score=core.score(x[i],params)
            loss=torch.nn.functional.binary_cross_entropy_with_logits(score,torch.tensor([float(labels[i])],device=device))
            if not torch.isfinite(loss):raise ContractError('inner adapter nonfinite loss')
            loss.backward();norm=torch.nn.utils.clip_grad_norm_(active,1.,error_if_nonfinite=True);opt.step()
            losses.append({'epoch':epoch,'case':i,'loss':float(loss.detach()),'grad_norm':float(norm)})
    fitted={k:v.detach().cpu().contiguous() for k,v in params.items()}
    _validate_tensors(fitted,sw,tw,rank)
    if not adapt_input and any(not torch.equal(fitted[k],t[k].cpu()) for k in ('left','right','bias')):
        raise ContractError('inner adapter fixed input changed')
    if core.span is not None and any(p.requires_grad or p.grad is not None for layer in core.span.layers for p in layer.parameters()):
        raise ContractError('inner receiver weights changed training state')
    live={k:v.to(device) for k,v in fitted.items()}
    observed=_eval(core,x,labels,live)
    # No held features computed until optimization is over.
    hx=[core.latent(v) for v,_ in held];test=_eval(core,hx,[y for _,y in held],live)
    passed=observed['passed']==observed['cases'] and test['passed']==test['cases']
    report={'training':observed,'holdout':test,'initial_training':initial,'passed':passed,
        'admitted':bool(passed and core.mode=='pretrained' and adapt_input and not calibration),
        'training_sha256':_hash(train),'holdout_sha256':_hash(held),'holdout_oracle':holdout_oracle,
        'initial_fit':initial_fit,'conditioning':conditioning,'epochs':epochs,'steps':len(losses),
        'losses':losses,'input_adapted':adapt_input,'original_receiver_frozen':True,
        'input_update_norm':float(sum((fitted[k]-t[k].cpu()).double().square().sum() for k in ('left','right','bias')).sqrt())}
    if calibration:report['calibration_only']=True
    output.parent.mkdir(parents=True,exist_ok=True)
    stage=Path(tempfile.mkdtemp(prefix='.inner-adapter-',dir=output.parent))
    try:
        path=stage/'adapter.safetensors';save_file(fitted,str(path),metadata={'contract':CONTRACT})
        if validate_usage(cooperation,proof)!=train:raise ContractError('inner adapter source changed')
        if calibration and validate_usage(cooperation,calibration_proof)!=held:
            raise ContractError('inner adapter calibration source changed')
        m={'contract':CONTRACT,'core':core.ref,'usage_evidence':proof,'rank':rank,
           'parameters':sum(v.numel() for v in fitted.values()),'trainable_parameters':sum(v.numel() for v in active),
           'receiver_fp32_bytes':core.core_bytes,'artifact_sha256':digest(path),'artifact_bytes':path.stat().st_size,
           'report':report,'torch':str(torch.__version__)}
        if calibration:m['calibration_evidence']=calibration_proof
        _write(stage/'manifest.json',{'manifest':m,'sha256':_hash(m)});stage.rename(output);return m
    finally:
        if stage.exists():shutil.rmtree(stage)


class InnerSpanCompetence:
    """Strictly admitted usage-derived readout with live evidence guard."""
    def __init__(self,core,root,*,evidence_store):
        if not isinstance(core,InnerSpan):raise ContractError('inner adapter core')
        root=Path(root);env=json.loads((root/'manifest.json').read_text(encoding='utf-8'));m=env['manifest']
        if _hash(m)!=env['sha256'] or m['contract']!=CONTRACT or m['core']!=core.ref:
            raise ContractError('inner adapter manifest integrity')
        r=m['report']
        if (core.mode!='pretrained' or r.get('calibration_only',False) or 'calibration_evidence' in m
            or r['input_adapted'] is not True or r['admitted'] is not True
            or r['passed'] is not True or r['original_receiver_frozen'] is not True
            or any(not r[k]['cases'] or r[k]['passed']!=r[k]['cases'] for k in ('training','holdout'))):
            raise ContractError('inner adapter not admitted')
        path=root/'adapter.safetensors'
        if path.stat().st_size!=m['artifact_bytes'] or path.stat().st_size>4*4096*66+65536 or digest(path)!=m['artifact_sha256']:
            raise ContractError('inner adapter artifact integrity')
        t=load_file(str(path));_validate_tensors(t,core.source_width,core.target_width,m['rank'])
        if sum(v.numel() for v in t.values())!=m['parameters']:raise ContractError('inner adapter parameter count')
        self.core=core;self.m=m;self.store=evidence_store;self.t=t
        self._sha=env['sha256'];self._tensor_sha=_hash({k:v.tolist() for k,v in sorted(t.items())})
        self.assert_live()

    def assert_live(self):
        if (_hash(self.m)!=self._sha or self.core.ref!=self.m['core']
            or _hash(self.core.source.store.manifest)!=self.core.source.ref['store_sha256']
            or _hash(self.core.store.manifest)!=self.m['core'].get('receiver_store_sha256',self.core.source.ref['store_sha256'])
            or self.core.source_width!=self.core.source.store.config.hidden_size
            or self.core.target_width!=self.core.store.config.hidden_size
            or _hash({k:v.tolist() for k,v in sorted(self.t.items())})!=self._tensor_sha):
            raise ContractError('inner adapter changed')
        if _hash(validate_usage(self.store,self.m['usage_evidence']))!=self.m['report']['training_sha256']:
            raise ContractError('inner adapter evidence integrity')

    @torch.no_grad()
    def predict(self,tokens):
        self.assert_live()
        score=self.core.score(self.core.latent(tokens),{k:v.to(self.core.store.device) for k,v in self.t.items()})
        return int(score.item()>0)
