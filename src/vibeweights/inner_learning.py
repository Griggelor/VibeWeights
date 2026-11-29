"""Local experience-plan selection using receipt-only calibration.

Each inner span tests its own learnability on both compatible reference
ports. No final oracle input, no population ranking, no admission from
calibration. All selected evidence plans and requests are hash bound.
"""
import json
import tempfile
from pathlib import Path
from .abi import ContractError
from .coalition import Cooperation
from .environment import identifier
from .qwen3_fragments import _hash
from .local_learning import _window,_select,generation_parent,generation_contribution
from . import social_revisions
from .usage_adapters import collect_usage,validate_usage
from .inner_span_task import InnerSpan,fit_inner_experiment

CONTRACT='inner-learning-request-v1'
POLICY={'scan_limit':1024,'recent_cases':32,'expanded_cases':64,
        'cal_per_class':4,'min_cal_correct':6,'min_per_class_correct':2,
        'rank':16,'epochs':2}


def _within(cases,policy):
    return (len(cases)*policy['epochs']<=128 and sum(len(x) for x,_ in cases)<=512
            and min(sum(y==k for _,y in cases) for k in (0,1))>=4)


def _proofs(receipt):
    if 'calibration' in receipt:yield receipt['calibration']
    for plan in receipt.get('plans',[]):
        for key in ('full_proof','fit_proof'):
            if key in plan:yield plan[key]


def _validate(cooperation,receipt):
    boundary=receipt.get('generation_parent_sha256')
    chain=social_revisions.history(cooperation.db,receipt['session']) if boundary is not None else None
    if chain is not None:generation_parent(chain,boundary)
    for proof in _proofs(receipt):
        validate_usage(cooperation,proof)
        if boundary is not None:
            if proof['session']!=receipt['session']:raise ContractError('learning generation session')
            for source in proof['sources']:
                row=cooperation.db.execute('SELECT receipt FROM social_episodes_v1 WHERE session=? AND episode=?',
                    (proof['session'],source['episode'])).fetchone()
                if row is None or not generation_contribution(chain,boundary,json.loads(row[0])):
                    raise ContractError('learning generation contribution missing')


def propose_inner_learning(cooperation,core,session,*,oracle_id,generation_parent_sha=None):
    """Two independent port decisions; does not accept a final holdout."""
    if not isinstance(cooperation,Cooperation) or not isinstance(core,InnerSpan):
        raise ContractError('inner learning candidate')
    if cooperation.db.in_transaction:raise ContractError('inner learning requires idle store')
    policy=dict(POLICY);eligible,counts=_window(cooperation,session,oracle_id,policy['scan_limit'],generation_parent_sha=generation_parent_sha)
    receipts=[]
    with tempfile.TemporaryDirectory(prefix='vibe-inner-calibration-') as tmp:
        for port in (0,1):
            ids,cov=_select(eligible,port,policy['recent_cases'])
            full_ids,full_cov=_select(eligible,port,policy['expanded_cases'])
            receipt={'contract':CONTRACT,'core':core.ref,'session':session,'oracle_id':oracle_id,
                'port':port,'policy':policy,'coverage':{**counts,'recent':cov,'expanded':full_cov},
                'plans':[],'status':'INSUFFICIENT_EVIDENCE','selected':None}
            if generation_parent_sha is not None:receipt['generation_parent_sha256']=generation_parent_sha
            if min(cov['class_counts'])<2*policy['cal_per_class']:
                receipts.append(receipt);continue
            recent,recent_proof=collect_usage(cooperation,session,ids,port=port,oracle_id=oracle_id)
            expanded,expanded_proof=collect_usage(cooperation,session,full_ids,port=port,oracle_id=oracle_id)
            if not set(ids)<=set(full_ids):raise ContractError('inner learning history not nested')
            # Same latest four examples per class reserved for both plans.
            cal_idx=sorted(i for k in (0,1) for i in [j for j,(_,y) in enumerate(recent) if y==k][-policy['cal_per_class']:])
            cal_ids=[ids[i] for i in cal_idx];cal,cal_proof=collect_usage(cooperation,session,cal_ids,port=port,oracle_id=oracle_id)
            receipt['calibration']=cal_proof
            plans=[('recent',ids,recent,recent_proof)]
            if full_ids!=ids:plans.append(('expanded',full_ids,expanded,expanded_proof))
            for name,all_ids,all_cases,all_proof in plans:
                row={'name':name,'full_proof':all_proof,'full_cases':len(all_cases),'requested':False}
                fit_ids=[e for e in all_ids if e not in cal_ids]
                fit_cases,fit_proof=collect_usage(cooperation,session,fit_ids,port=port,oracle_id=oracle_id)
                row['fit_proof']=fit_proof
                if not _within(all_cases,policy) or not _within(fit_cases,policy):
                    row['status']='BUDGET_OR_CLASS_LIMIT';receipt['plans'].append(row);continue
                result=fit_inner_experiment(core,cooperation,fit_proof,None,holdout_oracle=oracle_id,
                    output=Path(tmp)/f'p{port}-{name}',rank=policy['rank'],epochs=policy['epochs'],
                    calibration_proof=cal_proof)['report']
                if result['admitted'] or not result.get('calibration_only'):
                    raise ContractError('inner learning calibration must not admit')
                a,c=result['training'],result['holdout']
                correct=[sum(p==t==k for p,t in zip(c['predictions'],c['expected'])) for k in (0,1)]
                requested=(a['passed']==a['cases'] and c['passed']>=policy['min_cal_correct']
                    and min(correct)>=policy['min_per_class_correct'])
                row.update(status='ELIGIBLE' if requested else 'ABSTAINED',requested=requested,
                    training=a,calibration=c,calibration_correct_by_class=correct,steps=result['steps'])
                receipt['plans'].append(row)
            choices=[v for v in receipt['plans'] if v['requested']]
            if choices:
                # Local plan comparison only, not a population-wide rank.
                best=min(choices,key=lambda v:(-v['calibration']['passed'],v['full_cases'],v['name']))
                receipt.update(status='REQUESTED',selected=best['name'])
            else:receipt['status']='ABSTAINED'
            receipts.append(receipt)
    db=cooperation.db;db.execute('BEGIN IMMEDIATE')
    try:
        db.execute('CREATE TABLE IF NOT EXISTS inner_learning_requests_v1(id TEXT PRIMARY KEY, receipt TEXT NOT NULL, sha TEXT NOT NULL)')
        saved=[]
        for receipt in receipts:
            _validate(cooperation,receipt)
            key=_hash(receipt);raw=json.dumps(receipt,sort_keys=True,separators=(',',':'),allow_nan=False)
            prior=db.execute('SELECT receipt,sha FROM inner_learning_requests_v1 WHERE id=?',(key,)).fetchone()
            if prior is None:db.execute('INSERT INTO inner_learning_requests_v1 VALUES(?,?,?)',(key,raw,key))
            elif prior!=(raw,key):raise ContractError('inner learning request integrity')
            saved.append({'id':key,**receipt})
        db.commit();return saved
    except BaseException:
        db.rollback();raise


def fit_inner_request(cooperation,core,request_id,holdout,*,holdout_oracle,output):
    if not isinstance(cooperation,Cooperation) or not isinstance(core,InnerSpan):
        raise ContractError('inner learning request executor')
    identifier(request_id)
    db=cooperation.db
    if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='inner_learning_requests_v1'").fetchone() is None:
        raise ContractError('inner learning request missing')
    row=db.execute('SELECT receipt,sha FROM inner_learning_requests_v1 WHERE id=?',(request_id,)).fetchone()
    if row is None:raise ContractError('inner learning request missing')
    receipt=json.loads(row[0])
    if (_hash(receipt)!=request_id or row[1]!=request_id or receipt.get('contract')!=CONTRACT
        or receipt.get('core')!=core.ref or receipt.get('policy')!=POLICY):
        raise ContractError('inner learning request integrity')
    if receipt['status']!='REQUESTED':raise ContractError('inner learning request abstained')
    _validate(cooperation,receipt)
    choices=[v for v in receipt['plans'] if v['requested']]
    if not choices:raise ContractError('inner learning request no eligible plan')
    best=min(choices,key=lambda v:(-v['calibration']['passed'],v['full_cases'],v['name']))
    if best['name']!=receipt['selected']:raise ContractError('inner learning selected plan integrity')
    return fit_inner_experiment(core,cooperation,best['full_proof'],holdout,holdout_oracle=holdout_oracle,
        output=output,rank=POLICY['rank'],epochs=POLICY['epochs'])
