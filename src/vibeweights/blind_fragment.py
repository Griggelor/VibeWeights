"""Unknown-competence experimental fragment compositions.

No topic, assigned input/output port, competency mapping or pre-admission
semantic gate. Structural technical gate only; independent task verifier
still decides every experimental group release. Never production admission.
"""
import json
import math
import random
import shutil
import tempfile
from pathlib import Path
import torch
from safetensors.torch import save_file,load_file
from .abi import ContractError
from .environment import identifier
from .coalition import Cooperation
from .qwen3_fragments import FragmentStore,DecoderSpan,_hash,_write
from .fragment_adapters import pool_latent
from .fragment_multiport import unpack_ports,pack_ports
from .factory import digest
from . import social_revisions

CONTRACT='blind-fragment-composition-v1'
MIN_EXPERIENCE=8
EXPERIENCE_WINDOW=4096
RANDOM_EXPLORATION=('IDENTICAL_WEIGHT_CLONE','RANDOM_WEIGHT_MUTATION')
THRESHOLD=.8
FEATURE_DEFAULT='concat-mean-v1'
FEATURE_SEGMENTS='segment-mean-last-v1'
MAX_FEATURE_WIDTH=65536

def feature_width(pool,count,mode):
    if mode not in (FEATURE_DEFAULT,FEATURE_SEGMENTS):raise ContractError('blind feature mode')
    h=pool.store.config.hidden_size*(1 if mode==FEATURE_DEFAULT else 2*count)
    if not 1<=h<=MAX_FEATURE_WIDTH:raise ContractError('blind feature width')
    return h

def _plan(store,plan):
    if type(plan) not in (tuple,list) or not 1<=len(plan)<=4:
        raise ContractError('blind fragment plan')
    result=[];used=set()
    for part in plan:
        if (type(part) not in (tuple,list) or len(part)!=2
            or any(type(v) is not int for v in part)):
            raise ContractError('blind fragment span')
        a,b=part
        if not 0<=a<b<=store.config.num_hidden_layers or b-a>8 or set(range(a,b))&used:
            raise ContractError('blind fragment span overlap/bounds')
        used.update(range(a,b));result.append([a,b])
    if len(used)>16:raise ContractError('blind fragment block budget')
    return result

def _source(pool,plan,mode=FEATURE_DEFAULT):
    store=pool.store
    if mode not in (FEATURE_DEFAULT,FEATURE_SEGMENTS):raise ContractError('blind feature mode')
    result={'store_sha256':_hash(store.manifest),'embedding_sha256':store.manifest['embedding']['sha256'],
            'blocks':[[v['sha256'] for v in store.manifest['blocks'][a:b]] for a,b in plan],
            'max_tokens':store.max_tokens,'separator':pool.separator,
            'pooling':'token-l2-mean-v1'}
    if mode!=FEATURE_DEFAULT:result['feature_mode']=mode
    if getattr(pool,'q8_experimental',False):result['q8_material']=pool.material_source(plan)
    return result

class BlindNativePool:
    """Shared frozen tensors for same-source reference candidates.

    Logical archive is separate; this small CPU experiment does not claim
    physical eviction of shared tensors. No full teacher model is loaded.
    """
    def __init__(self,store,*,separator):
        if (not isinstance(store,FragmentStore) or type(separator) is not int
            or not 0<=separator<store.config.vocab_size or store.max_tokens<128):
            raise ContractError('blind fragment source transport')
        self.store=store;self.separator=separator;self.embedding=None;self.spans={};self.blocks={}
        self.source_sha=_hash(store.manifest)
    @staticmethod
    def _layer_bytes(layer):
        return sum(p.numel()*p.element_size() for p in layer.parameters())

    def weight_bytes(self):
        return ((0 if self.embedding is None else self.embedding.numel()*self.embedding.element_size())
            +sum(self._layer_bytes(layer) for layer in self.blocks.values()))

    def sharing_report(self):
        logical=sum(self._layer_bytes(layer) for span in self.spans.values() for layer in span.layers)
        unique=sum(self._layer_bytes(layer) for layer in self.blocks.values())
        return {'cached_blocks':sorted(self.blocks),'cached_spans':[list(k) for k in sorted(self.spans)],
                'span_reference_parameter_bytes':logical,'unique_block_parameter_bytes':unique,
                'embedding_parameter_bytes':0 if self.embedding is None else self.embedding.numel()*self.embedding.element_size(),
                'span_reference_count':sum(len(span.layers) for span in self.spans.values()),
                'unique_block_count':len(self.blocks),
                'scope':'pool-owned parameter tensors; not allocator or process-wide memory'}

    def _load_span(self,start,stop):
        return self.store.load_span(start,stop)

    def _span(self,start,stop):
        key=(start,stop)
        if key in self.spans:return self.spans[key]
        # Load contiguous runs of missing blocks. Each loaded module is keyed
        # by its original block index within this single pinned source/device.
        i=start
        while i<stop:
            if i in self.blocks:i+=1;continue
            j=i+1
            while j<stop and j not in self.blocks:j+=1
            span=self._load_span(i,j)
            self.blocks.update(zip(range(i,j),span.layers))
            i=j
        view=DecoderSpan(self.store.config,[self.blocks[i] for i in range(start,stop)],start,stop,
                         self.store.device,self.store.max_tokens)
        self.spans[key]=view
        return view

    def trim(self,active_plans):
        """Drop only owned references no active candidate needs.

        Single trusted residency owner at episode boundaries. Shared ranges
        and embedding are preserved while an active candidate needs them.
        Tensor payload bytes, not allocator or process-wide memory.
        """
        active={tuple(pair) for plan in active_plans for pair in _plan(self.store,plan)}
        before=self.weight_bytes();removed=[]
        needed={i for a,b in active for i in range(a,b)}
        for key in sorted(set(self.spans)-active):
            del self.spans[key];removed.append(list(key))
        released=sorted(set(self.blocks)-needed)
        for i in released:del self.blocks[i]
        if not active:self.embedding=None
        return {'before_bytes':before,'after_bytes':self.weight_bytes(),'released_spans':removed,
                'released_blocks':released,'cached_blocks':sorted(self.blocks),
                'cached_spans':[list(k) for k in sorted(self.spans)],'embedding_resident':self.embedding is not None,
                'sharing':self.sharing_report()}

    def features(self,plan,payload,count,mode=FEATURE_DEFAULT):
        """Historical CPU feature boundary for reproducible fitting."""
        return self.features_on_device(plan,payload,count,mode).cpu()

    @torch.inference_mode()
    def features_on_device(self,plan,payload,count,mode=FEATURE_DEFAULT):
        if _hash(self.store.manifest)!=self.source_sha:raise ContractError('blind fragment source changed')
        plan=_plan(self.store,plan)
        groups=unpack_ports(payload,count)
        feature_width(self,count,mode)
        if mode==FEATURE_SEGMENTS:
            # All segments, same native weights; no input/output assignment.
            views=[]
            for g in groups:
                h=self._encode(plan,list(g))
                views.extend((pool_latent(h,'token-l2-mean-v1'),pool_latent(h,'last-l2-v1')))
            return torch.cat(views)/math.sqrt(len(views))
        tokens=[]
        for i,g in enumerate(groups):
            if i:tokens.append(self.separator)
            tokens.extend(g)
        return pool_latent(self._encode(plan,tokens),'token-l2-mean-v1')

    def ensure_plans(self,plans):
        """Eagerly reconstruct only authorized active plans, without inference."""
        if _hash(self.store.manifest)!=self.source_sha:raise ContractError('blind fragment source changed')
        spans={tuple(p) for plan in plans for p in _plan(self.store,plan)}
        if not spans:return
        if self.embedding is None:
            self.embedding=self.store._load(self.store.manifest['embedding'])['weight'].to(self.store.device,dtype=torch.float32)
        for a,b in sorted(spans):self._span(a,b)

    def _encode(self,plan,tokens):
        if not 1<=len(tokens)<=self.store.max_tokens or any(t>=self.store.config.vocab_size for t in tokens):
            raise ContractError('blind fragment native input')
        self.ensure_plans([plan])
        h=torch.nn.functional.embedding(torch.tensor([tokens],device=self.store.device),self.embedding)
        for a,b in plan:
            h=self._span(a,b).forward(h)
        return h

def _observed(cooperation,session,owner,artifact,episode,raw):
    spec_sha,receipt_raw,sha=raw
    r=json.loads(receipt_raw)
    if (_hash(r)!=sha or r['spec_sha256']!=spec_sha or r['session']!=session or r['episode']!=episode
        or r['contract']!='social-episodes-v1'):
        raise ContractError('blind fragment experience integrity')
    if 'selection_intervention' in r:return None
    if not any(u['owner']==owner and not u['peer'] for u in r['updates']):return None
    if owner not in r.get('evaluated_members',r['members']):return None
    chain=social_revisions.history(cooperation.db,session);old,revision=social_revisions.historical(chain,r)
    if old['cores'].get(owner)!=artifact:raise ContractError('blind fragment experience identity')
    iso=r.get('isolated_activation',{});solo=iso.get('solo',{}).get(owner)
    if solo is None:raise ContractError('blind fragment experience solo')
    delta=solo['utility']-iso['empty']['utility']
    if not math.isfinite(delta) or not -2<=delta<=2:raise ContractError('blind fragment experience utility')
    return {'episode':episode,'receipt_sha256':sha,'population_sha256':revision,
            'input_sha256':_hash(r['payload']),'solo_delta':delta,
            'released_positive':bool(r['verified'] and owner in r['members'] and r['marginal'].get(owner,0)>0)}

def _proof(cooperation,session,owner,artifact,rows,boundary=None):
    if not isinstance(cooperation,Cooperation):raise ContractError('blind fragment experience store')
    if len(rows)<MIN_EXPERIENCE or len(rows)>64 or len({r['input_sha256'] for r in rows})!=len(rows):
        raise ContractError('blind fragment distinct experience')
    proof={'session':session,'owner':owner,'artifact_sha256':artifact,'sources':rows,
            'mean_solo_delta':math.fsum(r['solo_delta'] for r in rows)/len(rows),
            'positive_solo':sum(r['solo_delta']>0 for r in rows),
            'released_positive':sum(r['released_positive'] for r in rows)}
    if boundary is not None:proof['after']=boundary
    return proof

def observe(cooperation,session,owner,artifact,*,after_episode=None):
    """Return bounded own real observations; no final holdout labels accepted."""
    if not isinstance(cooperation,Cooperation):raise ContractError('blind fragment experience store')
    identifier(session);identifier(owner)
    from .experience_boundary import experience_boundary
    if after_episode is None:
        boundary=None
        rows=cooperation.db.execute('SELECT episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1 WHERE session=? ORDER BY rowid DESC LIMIT ?',(session,EXPERIENCE_WINDOW)).fetchall()
    else:
        cutoff,boundary=experience_boundary(cooperation,session,after_episode,scope='blind fragment experience')
        rows=cooperation.db.execute('SELECT episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1 WHERE session=? AND rowid>? ORDER BY rowid DESC LIMIT ?',(session,cutoff,EXPERIENCE_WINDOW)).fetchall()
    seen=set();eligible=[]
    for ep,*raw in rows:
        rec=_observed(cooperation,session,owner,artifact,ep,raw)
        if rec is not None and rec['input_sha256'] not in seen:
            seen.add(rec['input_sha256']);eligible.append(rec)
        if len(eligible)==64:break
    if len(eligible)<MIN_EXPERIENCE:return None
    return _proof(cooperation,session,owner,artifact,eligible,boundary)

def validate_experience(cooperation,proof):
    if not isinstance(cooperation,Cooperation) or not isinstance(proof,dict):
        raise ContractError('blind fragment experience store')
    try:
        session=proof['session'];owner=proof['owner'];artifact=proof['artifact_sha256'];rows=[]
        cutoff,boundary=None,None
        if 'after' in proof:
            from .experience_boundary import experience_boundary
            cutoff,boundary=experience_boundary(cooperation,session,proof['after']['episode'],scope='blind fragment experience')
            if proof['after']!=boundary:raise ContractError('blind fragment experience boundary changed')
        for ref in proof['sources']:
            raw=cooperation.db.execute('SELECT rowid,spec_sha,receipt,receipt_sha FROM social_episodes_v1 WHERE session=? AND episode=?',(session,ref['episode'])).fetchone()
            if raw is None:raise ContractError('blind fragment experience missing')
            if cutoff is not None and raw[0]<=cutoff:raise ContractError('blind fragment experience predates boundary')
            rec=_observed(cooperation,session,owner,artifact,ref['episode'],raw[1:])
            if rec is None or rec!=ref:raise ContractError('blind fragment experience changed')
            rows.append(rec)
        if _proof(cooperation,session,owner,artifact,rows,boundary)!=proof:raise ContractError('blind fragment experience changed')
    except ContractError:raise
    except (ValueError,TypeError,KeyError) as e:raise ContractError('blind fragment experience integrity') from e

def _stage(pool,output,*,id,count,plan,seed,w,b,parents,creation,scale,group_evidence=None,feature_mode=FEATURE_DEFAULT):
    identifier(id)
    if not isinstance(pool,BlindNativePool) or type(count) is not int or not 3<=count<=8 or type(seed) is not int or not 0<=seed<2**63:
        raise ContractError('blind fragment candidate contract')
    if getattr(pool,'q8_experimental',False) and creation!='BLIND_COMPOSITION':
        raise ContractError('Q8 reproduction requires a material-aware contract')
    plan=_plan(pool.store,plan);h=feature_width(pool,count,feature_mode)
    if (w.shape!=(count,h) or b.shape!=(count,) or any(v.dtype!=torch.float32 or not torch.isfinite(v).all() for v in (w,b))):
        raise ContractError('blind fragment adapter shape')
    output=Path(output).resolve()
    if output.exists():raise ContractError('blind fragment candidate already exists')
    output.parent.mkdir(parents=True,exist_ok=True)
    stage=Path(tempfile.mkdtemp(prefix='.blind-',dir=output.parent))
    try:
        save_file({'w':w.contiguous(),'b':b.contiguous()},str(stage/'adapter.safetensors'),metadata={'contract':CONTRACT})
        m={'contract':CONTRACT,'id':id,'source':_source(pool,plan,feature_mode),'plan':plan,'output_width':count,
            'seed':seed,'creation':creation,'parents':parents,'mutation_scale':scale,
            'threshold':THRESHOLD,'adapter_sha256':digest(stage/'adapter.safetensors'),
            'status':'EXPERIMENTAL_UNKNOWN_COMPETENCE'}
        if group_evidence is not None:m['group_evidence']=group_evidence
        _write(stage/'manifest.json',{'manifest':m,'sha256':_hash(m)});stage.rename(output)
        return m
    finally:
        if stage.exists():shutil.rmtree(stage)

def stage_blind(pool,output,*,id,count,plan,seed,feature_mode=FEATURE_DEFAULT):
    """Deterministic blind composition with generic seeded readout, no task label."""
    if not isinstance(pool,BlindNativePool) or type(count) is not int or not 3<=count<=8 or type(seed) is not int or not 0<=seed<2**63:
        raise ContractError('blind fragment candidate contract')
    g=torch.Generator().manual_seed(seed)
    w=torch.randn(count,feature_width(pool,count,feature_mode),generator=g)
    b=torch.zeros(count)
    return _stage(pool,output,id=id,count=count,plan=plan,seed=seed,w=w,b=b,
                  parents=[],creation='BLIND_COMPOSITION',scale=None,feature_mode=feature_mode)

class BlindFragmentCore:
    def __init__(self,pool,root,*,evidence_store=None):
        if not isinstance(pool,BlindNativePool):raise ContractError('blind fragment pool')
        root=Path(root);env=json.loads((root/'manifest.json').read_text(encoding='utf-8'));m=env['manifest']
        plan=_plan(pool.store,m['plan']);count=m['output_width']
        mode=m['source'].get('feature_mode',FEATURE_DEFAULT)
        if (_hash(m)!=env['sha256'] or m['contract']!=CONTRACT or m['source']!=_source(pool,plan,mode)
            or m['threshold']!=THRESHOLD or m['status']!='EXPERIMENTAL_UNKNOWN_COMPETENCE'
            or type(count) is not int or not 3<=count<=8 or type(m['seed']) is not int or not 0<=m['seed']<2**63
            or m['creation'] not in ('BLIND_COMPOSITION','EXPERIENTIAL_MUTATION','EXPERIENTIAL_RECOMBINATION','EXPERIENTIAL_CONSOLIDATION',*RANDOM_EXPLORATION)
            or type(m['parents']) is not list or (m['creation']!='EXPERIENTIAL_CONSOLIDATION' and len(m['parents'])!=({'BLIND_COMPOSITION':0,'EXPERIENTIAL_MUTATION':1,'EXPERIENTIAL_RECOMBINATION':2,**dict.fromkeys(RANDOM_EXPLORATION,1)}.get(m['creation'])))
            or ('group_evidence' in m)!=(m['creation']=='EXPERIENTIAL_CONSOLIDATION')):
            raise ContractError('blind fragment manifest integrity')
        if getattr(pool,'q8_experimental',False) and m['creation']!='BLIND_COMPOSITION':
            raise ContractError('Q8 reproduction requires a material-aware contract')
        self.id=identifier(m['id']);self.output_width=count;self.artifact_sha256=env['sha256'];self.m=m;self.pool=pool
        self.evidence_store=evidence_store
        self.feature_mode=mode;self.feature_width=feature_width(pool,count,mode)
        self.root=root.resolve()
        path=self.root/'adapter.safetensors'
        if path.stat().st_size>4*count*(self.feature_width+1)+65536 or digest(path)!=m['adapter_sha256']:
            raise ContractError('blind fragment adapter integrity')
        t=load_file(str(path));h=self.feature_width
        if (set(t)!={'w','b'} or t['w'].shape!=(count,h) or t['b'].shape!=(count,)
            or any(v.dtype!=torch.float32 or not torch.isfinite(v).all() for v in t.values())):
            raise ContractError('blind fragment adapter tensor')
        self._tensor_sha=_hash({k:v.tolist() for k,v in sorted(t.items())})
        self._t={k:v.to(self.pool.store.device) for k,v in t.items()};self.assert_live()
        self._t=None  # Reconstruction does not keep an archived adapter resident.
    @property
    def t(self):
        """Historical CPU material view used by mutation/fitting; no GPU host cache."""
        t=self.resident_adapter()
        return t if self.pool.store.device.type=='cpu' else {k:v.detach().cpu() for k,v in t.items()}

    def resident_adapter(self):
        if self._t is None:
            path=self.root/'adapter.safetensors'
            if not path.is_file() or path.stat().st_size>4*self.output_width*(self.feature_width+1)+65536 or digest(path)!=self.m['adapter_sha256']:
                raise ContractError('blind fragment adapter integrity')
            t=load_file(str(path));h=self.feature_width
            if (set(t)!={'w','b'} or t['w'].shape!=(self.output_width,h) or t['b'].shape!=(self.output_width,)
                or any(v.dtype!=torch.float32 or not torch.isfinite(v).all() for v in t.values())
                or _hash({k:v.tolist() for k,v in sorted(t.items())})!=self._tensor_sha):
                raise ContractError('blind fragment adapter tensor')
            self._t={k:v.to(self.pool.store.device) for k,v in t.items()}
        if (set(self._t)!={'w','b'} or any(v.device!=self.pool.store.device or v.dtype!=torch.float32 for v in self._t.values())):
            raise ContractError('blind fragment adapter device')
        return self._t
    def adapter_bytes(self):
        return 0 if self._t is None else sum(v.numel()*v.element_size() for v in self._t.values())
    def release_adapter(self):
        self._t=None
    def assert_live(self):
        if (_hash(self.m)!=self.artifact_sha256 or self.m['source']!=_source(self.pool,self.m['plan'],self.feature_mode)
            or self.feature_width!=feature_width(self.pool,self.output_width,self.feature_mode)
            or self.id!=self.m['id'] or self.output_width!=self.m['output_width']
            or _hash({k:v.tolist() for k,v in sorted(self.resident_adapter().items())})!=self._tensor_sha):
            raise ContractError('blind fragment changed')
        if self.m['creation']=='EXPERIENTIAL_CONSOLIDATION':
            from .coalition_consolidation import validate_group
            proof=self.m['group_evidence'];validate_group(self.evidence_store,proof)
            if self.m['parents']!=proof['parents'] or proof['output_width']!=self.output_width:
                raise ContractError('consolidation parent identity')
        elif self.m['creation'] in RANDOM_EXPLORATION:
            from .random_weight_exploration import validate_exploration
            validate_exploration(self.evidence_store,self.m,self.t)
        else:
            for proof in self.m['parents']:validate_experience(self.evidence_store,proof)
    def assert_admission(self,cooperation,session,count):
        self.assert_live()
        if self.output_width!=count or (self.m['parents'] and (self.evidence_store is not cooperation or
            any(p['session']!=session for p in self.m['parents']))):
            raise ContractError('blind fragment experimental provenance')
        # Shape/finite execution test only, never a competence assignment.
        out=self.contribute(pack_ports([[0] for _ in range(count)]))
        if len(out)!=count or any(v not in (-1.,0.,1.) for v in out):
            raise ContractError('blind fragment technical admission')
    def named_buffer_requirements(self,payload):
        groups=unpack_ports(payload,self.output_width)
        lengths=[len(g) for g in groups]
        if self.feature_mode==FEATURE_DEFAULT:lengths=[sum(lengths)+len(lengths)-1]
        plan=_plan(self.pool.store,self.m['plan'])
        if getattr(self.pool,"q8_experimental",False):
            bounds=self.pool.workspace_boundaries(plan,lengths)
        else:bounds=[["Qwen explicit mask buffers",DecoderSpan.mask_payload_bytes(n)] for n in lengths for _ in plan]
        return {"device":str(self.pool.store.device),"boundaries":bounds}

    def logical_workload(self,payload):
        groups=unpack_ports(payload,self.output_width)
        lengths=[len(g) for g in groups]
        if self.feature_mode==FEATURE_DEFAULT:lengths=[sum(lengths)+len(lengths)-1]
        source=self.pool.source_sha
        if getattr(self.pool,'q8_experimental',False):
            source=_hash([source,self.pool.material_source(self.m['plan'])])
        return {'source':source,'segments':lengths,
                'blocks':sum(end-start for start,end in self.m['plan']),
                'readout_macs':self.feature_width*self.output_width}

    @torch.inference_mode()
    def contribute(self,payload):
        self.assert_live()
        h=self.pool.features_on_device(self.m['plan'],payload,self.output_width,self.feature_mode)
        t=self.resident_adapter()
        if h.device!=self.pool.store.device:raise ContractError('blind fragment feature device')
        z=t['w']@h+t['b']
        if not torch.isfinite(z).all():raise ContractError('blind fragment nonfinite')
        return tuple(float(x>THRESHOLD)-float(x< -THRESHOLD) for x in z.tolist())

def spawn_variant(cooperation,session,parents,output,*,id,seed,after_episode=None):
    """Additive mutation/recombination after each parent has own experience.

    Feedback changes bounded exploration radius only. No target class/port,
    best expert score, or holdout enters the construction.
    """
    if (not isinstance(cooperation,Cooperation) or type(parents) not in (tuple,list)
        or not 1<=len(parents)<=2 or any(not isinstance(p,BlindFragmentCore) for p in parents)
        or len({p.id for p in parents})!=len(parents)
        or type(seed) is not int or not 0<=seed<2**63):
        raise ContractError('blind fragment variant contract')
    if any(getattr(p.pool,'q8_experimental',False) for p in parents):
        raise ContractError('Q8 reproduction requires a material-aware contract')
    if any(getattr(p,'full_materialized',False) for p in parents):
        raise ContractError('full material experts require material-aware structural reproduction')
    pool=parents[0].pool;count=parents[0].output_width
    mode=parents[0].feature_mode
    if any(p.pool is not pool or p.output_width!=count or p.feature_mode!=mode for p in parents):
        raise ContractError('blind fragment variant compatibility')
    proofs=[]
    for parent in parents:
        parent.assert_live()
        proof=observe(cooperation,session,parent.id,parent.artifact_sha256,after_episode=after_episode)
        if proof is None:return None
        proofs.append(proof)
    rng=random.Random(seed)
    if len(parents)==2:
        choices=[(a,b) for a in parents[0].m['plan'] for b in parents[1].m['plan']
                 if not set(range(*a))&set(range(*b))]
        if not choices:raise ContractError('blind fragment no disjoint recombination')
        a,b=rng.choice(choices);plan=[a,b];rng.shuffle(plan)
    else:
        a=rng.choice(parents[0].m['plan'])
        choices=[[i,i+min(3,pool.store.config.num_hidden_layers-i)] for i in range(pool.store.config.num_hidden_layers)
                 if not set(range(i,i+min(3,pool.store.config.num_hidden_layers-i)))&set(range(*a))]
        if not choices:raise ContractError('blind fragment no disjoint mutation')
        plan=[a,rng.choice(choices)];rng.shuffle(plan)
    # Favor smaller perturbations only for parents with positive observed
    # local utility; no competence label or prospective oracle search.
    mean=math.fsum(p['mean_solo_delta'] for p in proofs)/len(proofs)
    scale=.15 if mean>0 else .45;g=torch.Generator().manual_seed(seed)
    w=torch.stack([p.t['w'] for p in parents]).mean(0)+scale*torch.randn(parents[0].t['w'].shape,generator=g)
    b=torch.stack([p.t['b'] for p in parents]).mean(0)+scale*.2*torch.randn(count,generator=g)
    return _stage(pool,output,id=id,count=count,plan=plan,seed=seed,w=w,b=b,parents=proofs,
        creation='EXPERIENTIAL_MUTATION' if len(parents)==1 else 'EXPERIENTIAL_RECOMBINATION',scale=scale,feature_mode=mode)
