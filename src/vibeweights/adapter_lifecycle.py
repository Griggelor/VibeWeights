"""Durable staged adapter construction in the existing Catalog database.

Append-only PLAN -> BUILT -> QUALIFIED_STRUCTURAL/REJECTED receipts. No active
population mutation. Trusted host binds actual material revisions and data;
hashes establish local integrity, not authentication or semantic truth.
"""
import hashlib
import json
import math
import uuid
import torch
from safetensors.torch import save_file,load_file
from .abi import ContractError
from .environment import identifier
from .factory import Catalog,digest
from .adapter_constructor import ACTIONS,AdapterConstructor,signature,propose,make_candidate,candidate_residual

CONTRACT='adapter-construction-cycle-v1'
TABLE='adapter_construction_events_v1'
MAX_BYTES=2*1024*1024
# Eight real Granite chat-template prompts can occupy up to 1024 tokens.
# Still bounded: three FP32 input tensors at max width4096 = 48 MiB.
MAX_SPLIT_TOKENS=1024


def _json(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def _hash(x):return hashlib.sha256(_json(x).encode()).hexdigest()
def _hex(x):
    if type(x) is not str or len(x)!=64 or any(c not in '0123456789abcdef' for c in x):
        raise ContractError('construction material digest')
    return x

def _tensor(t):
    x=t.detach().cpu().contiguous()
    return _hash([list(x.shape),str(x.dtype),hashlib.sha256(x.reshape(-1).view(torch.uint8).numpy().tobytes()).hexdigest()])

def _state(m):return _hash({k:_tensor(v) for k,v in sorted(m.state_dict().items())})

def _data(pairs):
    rows=tuple(pairs)
    if not 2<=len(rows)<=16:raise ContractError('construction split count')
    result=[];inputs=[];hashes=[];tokens=0;dim=None
    for row in rows:
        if type(row) not in (tuple,list) or len(row)!=3:raise ContractError('construction pair')
        s,p,d=row
        if (not all(isinstance(x,torch.Tensor) and x.ndim==3 and x.dtype==torch.float32 and x.device.type=='cpu'
                    and torch.isfinite(x).all() for x in row) or s.shape!=p.shape or d.shape!=p.shape
                or s.shape[0]!=1 or not 1<=s.shape[1]<=128 or not 32<=s.shape[2]<=4096):
            raise ContractError('construction pair tensor contract')
        if dim is None:dim=s.shape[-1]
        if dim!=s.shape[-1]:raise ContractError('construction width')
        tokens+=s.shape[1]
        if tokens>MAX_SPLIT_TOKENS:raise ContractError('construction token budget')
        copy=tuple(x.detach().contiguous().clone() for x in row)
        a,b,c=map(_tensor,copy);inputs.append(_hash([a,b]));hashes.append(_hash([a,b,c]));result.append(copy)
    if len(set(inputs))!=len(inputs):raise ContractError('duplicate construction inputs')
    return tuple(result),{'input_hashes':inputs,'data_sha256':_hash(hashes),'cases':len(rows),'tokens':tokens,'dim':dim}

def _objective(pred,desired):
    return (pred-desired).square().mean()/desired.square().mean().clamp_min(1e-12)

class AdapterConstructionLifecycle:
    def __init__(self,catalog):
        if not isinstance(catalog,Catalog) or catalog.db.in_transaction:
            raise ContractError('construction lifecycle idle catalog')
        self.catalog=catalog;self.db=catalog.db
        self.db.execute(f'''CREATE TABLE IF NOT EXISTS {TABLE}(
            cycle TEXT NOT NULL, seq INTEGER NOT NULL, kind TEXT NOT NULL,
            record TEXT NOT NULL, sha TEXT NOT NULL, PRIMARY KEY(cycle,seq))''')
        self.db.commit()

    def history(self,cycle):
        identifier(cycle);records=[];prev=None
        raw=self.db.execute(f'SELECT seq,kind,record,sha FROM {TABLE} WHERE cycle=? ORDER BY seq LIMIT 4',(cycle,)).fetchall()
        allowed=[('PLAN',),('BUILT',),('QUALIFIED_STRUCTURAL','REJECTED')]
        for i,(seq,kind,record,sha) in enumerate(raw):
            try:r=json.loads(record)
            except ValueError as exc:raise ContractError('construction history JSON') from exc
            if (i>=3 or seq!=i or kind not in allowed[i] or type(r) is not dict
                or set(r)!={'contract','cycle','seq','kind','previous','payload'}
                or r['contract']!=CONTRACT or r['cycle']!=cycle or r['seq']!=i or r['kind']!=kind
                or r['previous']!=prev or _hash(r)!=sha or _json(r)!=record):
                raise ContractError('construction history integrity')
            records.append(dict(record=r,sha256=sha));prev=sha
        return records

    def _append(self,cycle,kind,payload,expected):
        if self.db.in_transaction:raise ContractError('construction idle transaction')
        self.db.execute('BEGIN IMMEDIATE')
        try:
            rows=self.history(cycle);last=rows[-1]['sha256'] if rows else None
            if last!=expected:raise ContractError('construction stale revision')
            legal={'PLAN':0,'BUILT':1,'QUALIFIED_STRUCTURAL':2,'REJECTED':2}
            if kind not in legal or len(rows)!=legal[kind]:raise ContractError('construction lifecycle transition')
            record=dict(contract=CONTRACT,cycle=cycle,seq=len(rows),kind=kind,previous=last,payload=payload)
            sha=_hash(record)
            self.db.execute(f'INSERT INTO {TABLE} VALUES(?,?,?,?,?)',(cycle,len(rows),kind,_json(record),sha))
            self.db.commit()
            return dict(record=record,sha256=sha)
        except BaseException:
            self.db.rollback();raise

    def plan(self,cycle,constructor,pairs,*,source_pin,target_pin,source_port,target_port,
             allowed=ACTIONS,steps=48,seed=301):
        identifier(cycle);identifier(source_port);identifier(target_port);_hex(source_pin);_hex(target_pin)
        if (type(constructor) is not AdapterConstructor or any(p.device.type!='cpu' for p in constructor.parameters())
            or type(steps) is not int or not 1<=steps<=256 or type(seed) is not int or not 0<=seed<=2**31-1):
            raise ContractError('construction plan policy')
        rows,data=_data(pairs);allowed=tuple(allowed)
        if 'skip' not in allowed or len(set(allowed))!=len(allowed) or any(x not in ACTIONS for x in allowed):
            raise ContractError('construction action authorization')
        before=_state(constructor)
        policy=dict(source_pin=source_pin,target_pin=target_pin,source_port=source_port,target_port=target_port,
            constructor_id=constructor.id,constructor_sha256=before,data=data,allowed=list(allowed),steps=steps,seed=seed,
            independent_structural_gate={'relative_to_skip':.9,'no_op_epsilon':1e-10})
        prior=self.history(cycle)
        if prior:
            if prior[0]['record']['payload']['policy']!=policy:raise ContractError('construction plan changed')
            return prior[0]
        decision=propose(constructor,signature(rows),allowed=allowed)
        if _state(constructor)!=before:raise ContractError('construction proposer changed')
        decision=json.loads(_json(decision))
        return self._append(cycle,'PLAN',dict(policy=policy,decision=decision),None)

    def build(self,cycle,pairs,*,expected_plan):
        _hex(expected_plan);hist=self.history(cycle)
        if not hist or hist[0]['sha256']!=expected_plan:raise ContractError('construction plan pin')
        p=hist[0]['record']['payload'];policy=p['policy'];action=p['decision']['action']
        rows,data=_data(pairs)
        if data!=policy['data']:raise ContractError('construction training data changed')
        if len(hist)>=2:
            if hist[1]['record']['payload']['material'] is not None:self.load(cycle,expected_build=hist[1]['sha256'])
            return hist[1]
        material=None;losses=[];steps=0
        if action!='skip':
            with torch.random.fork_rng(devices=[]):
                torch.manual_seed(policy['seed'])
                adapter=make_candidate(action,data['dim'],data['dim'])
            initial=_state(adapter)
            optimizer=torch.optim.AdamW(adapter.parameters(),lr=.002,weight_decay=.001)
            for i in range(policy['steps']):
                s,t,d=rows[i%len(rows)];optimizer.zero_grad(set_to_none=True)
                loss=_objective(candidate_residual(action,adapter,s,t),d)
                if not torch.isfinite(loss):raise ContractError('construction training nonfinite')
                loss.backward();torch.nn.utils.clip_grad_norm_(adapter.parameters(),1.);optimizer.step()
                losses.append(float(loss.detach()));steps+=1
            if any(not torch.isfinite(v).all() for v in adapter.state_dict().values()):
                raise ContractError('construction material nonfinite')
            temp=self.catalog.root/(uuid.uuid4().hex+'.tmp')
            try:
                save_file(adapter.state_dict(),temp,metadata={'contract':CONTRACT,'action':action})
                sha=digest(temp);size=temp.stat().st_size
                if size>MAX_BYTES:raise ContractError('construction material budget')
                path=self.catalog.root/(sha+'.safetensors')
                if path.is_symlink():raise ContractError('construction material symlink')
                if path.exists():
                    if digest(path)!=sha:raise ContractError('construction material collision')
                else:temp.replace(path)
                material=dict(file_sha256=sha,bytes=size,state_sha256=_state(adapter),initial_sha256=initial,
                    parameters=sum(v.numel() for v in adapter.parameters()))
            finally:temp.unlink(missing_ok=True)
        return self._append(cycle,'BUILT',dict(plan_sha256=expected_plan,action=action,material=material,
            optimizer_steps=steps,losses=losses),expected_plan)

    def load(self,cycle,*,expected_build):
        _hex(expected_build);hist=self.history(cycle)
        if len(hist)<2 or hist[1]['sha256']!=expected_build:raise ContractError('construction build pin')
        p=hist[0]['record']['payload'];b=hist[1]['record']['payload'];action=b['action']
        if b['plan_sha256']!=hist[0]['sha256'] or action!=p['decision']['action']:
            raise ContractError('construction material binding')
        m=b['material']
        if action=='skip':
            if m is not None:raise ContractError('construction skip material')
            return None
        sha=_hex(m['file_sha256']);path=self.catalog.root/(sha+'.safetensors')
        if (path.is_symlink() or not path.is_file() or type(m['bytes']) is not int
            or not 0<m['bytes']<=MAX_BYTES or path.stat().st_size!=m['bytes'] or digest(path)!=sha):
            raise ContractError('construction material integrity')
        from safetensors import safe_open
        with safe_open(str(path),framework='pt',device='cpu') as f:
            if f.metadata()!={'contract':CONTRACT,'action':action}:raise ContractError('construction material metadata')
            tensors={k:f.get_tensor(k) for k in f.keys()}
        dim=p['policy']['data']['dim'];rank=8 if action=='raw8' else 32
        shapes={'down.weight':(rank,dim),'up.weight':(dim,rank)}
        if (set(tensors)!=set(shapes) or any(tensors[k].shape!=shape or tensors[k].dtype!=torch.float32
                or not torch.isfinite(tensors[k]).all() for k,shape in shapes.items())
                or sum(t.numel() for t in tensors.values())!=m['parameters']):
            raise ContractError('construction material tensors')
        with torch.random.fork_rng(devices=[]):adapter=make_candidate(action,dim,dim)
        adapter.load_state_dict(tensors,strict=True);adapter.eval().requires_grad_(False)
        if _state(adapter)!=m['state_sha256']:raise ContractError('construction state digest')
        return adapter

    def qualify(self,cycle,held,*,expected_build,evaluator_id):
        identifier(evaluator_id);rows,data=_data(held);hist=self.history(cycle)
        if len(hist)<2 or hist[1]['sha256']!=expected_build:raise ContractError('construction qualification build')
        p=hist[0]['record']['payload']['policy'];action=hist[1]['record']['payload']['action']
        if data['dim']!=p['data']['dim'] or set(data['input_hashes'])&set(p['data']['input_hashes']):
            raise ContractError('construction qualification overlap')
        if len(hist)==3:
            old=hist[2]['record']['payload']
            if old['held']!=data or old['evaluator_id']!=evaluator_id:
                raise ContractError('construction qualification already committed')
            self.load(cycle,expected_build=expected_build)
            return hist[2]
        adapter=self.load(cycle,expected_build=expected_build)
        scores=[]
        with torch.no_grad():
            for s,t,d in rows:
                scores.append(dict(skip=float(_objective(torch.zeros_like(d),d)),
                    candidate=float(_objective(candidate_residual(action,adapter,s,t),d))))
        if any(not math.isfinite(v) for x in scores for v in x.values()):
            raise ContractError('construction qualification nonfinite')
        skip=sum(x['skip'] for x in scores)/len(scores)
        candidate=sum(x['candidate'] for x in scores)/len(scores)
        gate=p['independent_structural_gate']
        passed=skip<=gate['no_op_epsilon'] if action=='skip' else skip>gate['no_op_epsilon'] and candidate<gate['relative_to_skip']*skip
        result=dict(build_sha256=expected_build,evaluator_id=evaluator_id,held=data,scores=scores,
            mean_skip=skip,mean_candidate=candidate,passed=passed,scope='STRUCTURAL_ONLY',active=False)
        return self._append(cycle,'QUALIFIED_STRUCTURAL' if passed else 'REJECTED',result,expected_build)
