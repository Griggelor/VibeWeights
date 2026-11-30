"""Local consolidation of recurrent verified cooperative outputs."""
import json
import math
import random
import torch
from .abi import ContractError
from .coalition import Cooperation
from .environment import identifier
from .qwen3_fragments import _hash
from .fragment_multiport import unpack_ports
from . import social_revisions

CONTRACT='verified-coalition-consolidation-v1'
MIN_CASES=16
MAX_CASES=32
CAL_CASES=4
SCAN=4096
RIDGE=.001

def _receipt(chain,session,ep,raw,oracle_id):
    spec_sha,receipt_raw,sha=raw
    try:
        r=json.loads(receipt_raw)
        if (_hash(r)!=sha or r['spec_sha256']!=spec_sha or r['session']!=session or r['episode']!=ep
            or r['contract']!='social-episodes-v1'):
            raise ContractError('consolidation receipt integrity')
        if r['oracle_id']!=oracle_id or r['verified'] is not True or 'selection_intervention' in r or not r['updates']:return None
        spec,revision=social_revisions.historical(chain,r)
        n=spec['output_width']
        members=r['members'];c=r['contributions'];m=r['marginal'];without=r['without'];u=r['utility'];out=r['released']
        if not 2<=len(members)<=4:return None
        if (spec.get('reference_abi')!='signed-binary-multiport-v1' or type(members) is not list
            or members!=sorted(set(members)) or set(c)!=set(members) or set(m)!=set(c) or set(without)!=set(c)
            or not set(c)<=set(spec['cores']) or type(out) is not list or len(out)!=n or out!=r['candidate']
            or type(u) not in (int,float) or not math.isfinite(u) or not -1<=u<=1
            or any(type(v) is not list or len(v)!=n or any(type(x) not in (int,float) or not math.isfinite(x) for x in v) for v in c.values())):
            raise ContractError('consolidation contribution integrity')
        if any(x not in (-1.,0.,1.) for x in out):return None
        if [math.fsum(v[i] for v in c.values()) for i in range(n)]!=out:raise ContractError('consolidation release sum')
        used=set()
        learned={v['owner'] for v in r['updates'] if not v['peer']}
        for k,v in c.items():
            active={i for i,x in enumerate(v) if x}
            a=without[k]
            if (type(a['verified']) is not bool or type(a['utility']) not in (int,float) or not math.isfinite(a['utility']) or not -1<=a['utility']<=1
                or type(m[k]) not in (int,float) or not math.isclose(m[k],max(-1.,min(1.,u-a['utility'])),rel_tol=0,abs_tol=1e-12)):
                raise ContractError('consolidation marginal integrity')
            if not active or active&used or any(x not in (-1.,0.,1.) for x in v) or m[k]<=0 or a['verified'] or k not in learned:return None
            used.update(active)
        unpack_ports(r['payload'],n)
        return {'episode':ep,'receipt_sha256':sha,'population_sha256':revision,
                'input_sha256':_hash(r['payload']),'payload':r['payload'],'target':out,
                'parents':[{'session':session,'owner':k,'artifact_sha256':spec['cores'][k]} for k in members]}
    except ContractError:raise
    except (ValueError,TypeError,KeyError,OverflowError) as e:raise ContractError('consolidation receipt integrity') from e

def _proof(session,owner,oracle_id,rows,boundary=None):
    if not MIN_CASES<=len(rows)<=MAX_CASES:raise ContractError('consolidation case count')
    parents=rows[0]['parents'];n=len(rows[0]['target'])
    if (owner not in {p['owner'] for p in parents} or any(r['parents']!=parents or len(r['target'])!=n for r in rows)
        or len({r['input_sha256'] for r in rows})!=len(rows)):raise ContractError('consolidation group provenance')
    ordered=sorted(rows,key=lambda r:r['input_sha256'])
    train,cal=ordered[:-CAL_CASES],ordered[-CAL_CASES:]
    if min(len({tuple(r['target']) for r in part}) for part in (train,cal))<2:return None
    proof={'contract':CONTRACT,'session':session,'requester':owner,'oracle_id':oracle_id,'parents':parents,
            'output_width':n,'training':train,'calibration':cal}
    if boundary is not None:proof['after']=boundary
    return proof

def _boundary(cooperation,session,episode):
    """Bind the checkpoint boundary to an actual immutable receipt."""
    identifier(episode)
    raw=cooperation.db.execute(
        'SELECT rowid,spec_sha,receipt,receipt_sha FROM social_episodes_v1 WHERE session=? AND episode=?',
        (session,episode)).fetchone()
    if raw is None:raise ContractError('consolidation boundary missing')
    try:
        rowid,spec_sha,receipt_raw,sha=raw;r=json.loads(receipt_raw)
        if (_hash(r)!=sha or r['session']!=session or r['episode']!=episode
            or r['spec_sha256']!=spec_sha or r['contract']!='social-episodes-v1'):
            raise ContractError('consolidation boundary integrity')
        chain=social_revisions.history(cooperation.db,session)
        social_revisions.historical(chain,r)
        return rowid,{'episode':episode,'receipt_sha256':sha}
    except ContractError:raise
    except (KeyError,ValueError,TypeError) as e:raise ContractError('consolidation boundary integrity') from e

def request_group(cooperation,session,owner,*,oracle_id,seed,after_episode=None):
    """One local request from own actual co-occurrences, not central ranking."""
    if not isinstance(cooperation,Cooperation) or type(seed) is not int or not 0<=seed<2**63:
        raise ContractError('consolidation request')
    for s in (session,owner,oracle_id):identifier(s)
    chain=social_revisions.history(cooperation.db,session)
    if not chain or owner not in chain[-1][0]['cores']:raise ContractError('consolidation requester')
    groups={};targets={};conflicts=set()
    cutoff,boundary=(None,None) if after_episode is None else _boundary(cooperation,session,after_episode)
    if cutoff is None:
        receipts=cooperation.db.execute('SELECT episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1 WHERE session=? ORDER BY rowid DESC LIMIT ?',(session,SCAN))
    else:
        receipts=cooperation.db.execute('SELECT episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1 WHERE session=? AND rowid>? ORDER BY rowid DESC LIMIT ?',(session,cutoff,SCAN))
    for ep,*raw in receipts:
        r=_receipt(chain,session,ep,raw,oracle_id)
        if r is None or owner not in {p['owner'] for p in r['parents']}:continue
        key=_hash(r['parents']);x=r['input_sha256'];target=tuple(r['target'])
        known=targets.setdefault(key,{})
        if x in known and known[x]!=target:conflicts.add(key)
        known[x]=target
        group=groups.setdefault(key,{})
        if len(group)<MAX_CASES:group.setdefault(x,r)
    proofs=[]
    for key in sorted(groups):
        if key in conflicts or len(groups[key])<MIN_CASES:continue
        proof=_proof(session,owner,oracle_id,list(groups[key].values()),boundary)
        if proof is not None:proofs.append(proof)
    if not proofs:return None
    return random.Random(seed).choice(proofs)

def validate_group(cooperation,proof):
    if not isinstance(cooperation,Cooperation) or not isinstance(proof,dict) or proof.get('contract')!=CONTRACT:
        raise ContractError('consolidation proof')
    try:
        session=proof['session'];owner=proof['requester'];oracle_id=proof['oracle_id']
        for s in (session,owner,oracle_id):identifier(s)
        chain=social_revisions.history(cooperation.db,session);rows=[]
        cutoff,boundary=(None,None)
        if 'after' in proof:
            cutoff,boundary=_boundary(cooperation,session,proof['after']['episode'])
            if proof['after']!=boundary:raise ContractError('consolidation boundary changed')
        for ref in proof['training']+proof['calibration']:
            raw=cooperation.db.execute('SELECT rowid,spec_sha,receipt,receipt_sha FROM social_episodes_v1 WHERE session=? AND episode=?',(session,ref['episode'])).fetchone()
            if raw is None:raise ContractError('consolidation receipt missing')
            if cutoff is not None and raw[0]<=cutoff:raise ContractError('consolidation receipt predates boundary')
            r=_receipt(chain,session,ref['episode'],raw[1:],oracle_id)
            if r is None or r!=ref:raise ContractError('consolidation proof changed')
            rows.append(r)
        if _proof(session,owner,oracle_id,rows,boundary)!=proof:raise ContractError('consolidation proof changed')
        return rows
    except ContractError:raise
    except (ValueError,TypeError,KeyError,OverflowError) as e:raise ContractError('consolidation proof integrity') from e

def fit_readout(x,y,cal_x,cal_y):
    """Bounded ridge fit, targets are signed actual release vectors."""
    from .blind_fragment import THRESHOLD
    x=x.to(torch.float64);y=y.to(torch.float64);cal_x=cal_x.to(torch.float64);cal_y=cal_y.to(torch.float64)
    if (x.ndim!=2 or y.ndim!=2 or x.shape[0]!=y.shape[0] or cal_x.ndim!=2 or cal_y.ndim!=2
        or cal_x.shape[1]!=x.shape[1] or cal_y.shape!=(cal_x.shape[0],y.shape[1])
        or not 12<=len(x)<=28 or len(cal_x)!=CAL_CASES or not 1<=x.shape[1]<=65536 or not 3<=y.shape[1]<=8
        or any(not v.isfinite().all() for v in (x,y,cal_x,cal_y))
        or any(not ((v==-1)|(v==0)|(v==1)).all() for v in (y,cal_y))):
        raise ContractError('consolidation fit shape')
    mx=x.mean(0);my=y.mean(0)*2.;z=x-mx
    w=(z.T@torch.linalg.solve(z@z.T+RIDGE*torch.eye(len(x),dtype=z.dtype),2.*y-my)).T.float()
    b=(my-w.double()@mx).float()
    def exact(a,t):
        score=a.float()@w.T+b
        pred=(score>THRESHOLD).float()-(score< -THRESHOLD).float()
        return int((pred==t).all(1).sum())
    return w,b,{'training_cases':len(x),'training_passed':exact(x,y),
        'calibration_cases':len(cal_x),'calibration_passed':exact(cal_x,cal_y)}

def stage_consolidation(cooperation,pool,proof,output,*,id,plan,seed,feature_mode='concat-mean-v1',diagnostic_only=False):
    from .blind_fragment import _stage,_plan
    if type(diagnostic_only) is not bool:raise ContractError('consolidation diagnostic mode')
    validate_group(cooperation,proof);plan=_plan(pool.store,plan);n=proof['output_width']
    def data(rows):
        return torch.stack([pool.features(plan,r['payload'],n,feature_mode) for r in rows]),torch.tensor([r['target'] for r in rows])
    x,y=data(proof['training']);cx,cy=data(proof['calibration'])
    w,b,report=fit_readout(x,y,cx,cy)
    report.update(requester=proof['requester'],parents=[p['owner'] for p in proof['parents']],proof_sha256=_hash(proof),plan=plan)
    if feature_mode!='concat-mean-v1':report['feature_mode']=feature_mode
    if report['training_passed']!=report['training_cases'] or report['calibration_passed']!=report['calibration_cases']:
        return {'status':'ABSTAINED_CALIBRATION','report':report,'manifest':None}
    if diagnostic_only:return {'status':'CALIBRATED_DIAGNOSTIC','report':report,'manifest':None}
    m=_stage(pool,output,id=id,count=n,plan=plan,seed=seed,w=w,b=b,parents=proof['parents'],
             creation='EXPERIENTIAL_CONSOLIDATION',scale=None,group_evidence=proof,feature_mode=feature_mode)
    return {'status':'STAGED_EXPERIMENTAL','report':report,'manifest':m}
