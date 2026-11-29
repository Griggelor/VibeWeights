"""Strict multiport receipt-derived learning, separate from legacy two-port evidence."""
import json
import math
from .abi import ContractError
from .coalition import Cooperation
from .environment import identifier
from .qwen3_fragments import _hash
from .fragment_multiport import unpack_ports
from . import social_revisions

CONTRACT='usage-multiport-evidence-v1'
ABI='signed-binary-multiport-v1'

def _chain(cooperation,session):
    if not isinstance(cooperation,Cooperation):raise ContractError('multiport usage store')
    chain=social_revisions.history(cooperation.db,session)
    if not chain or chain[0][0].get('reference_abi')!=ABI:
        raise ContractError('multiport usage ABI')
    return chain

def _finite(v):
    return type(v) in (float,int) and math.isfinite(v)

def _eligible(chain,session,oracle_id,episode,raw):
    """Return actual released tokens and signed port labels or abstain.

    Reject integrity violations. Unverified, single-port, overlapping or
    nonpositive cooperation is not training evidence, even if exact release.
    """
    spec_sha,receipt_raw,receipt_sha=raw
    try:
        r=json.loads(receipt_raw);spec=chain[0][0];n=spec['output_width']
        if (_hash(r)!=receipt_sha or r.get('spec_sha256')!=spec_sha or r.get('contract')!='social-episodes-v1'
            or r.get('session')!=session or r.get('episode')!=episode):
            raise ContractError('multiport usage receipt integrity')
        if 'selection_intervention' in r or r['oracle_id']!=oracle_id or r['verified'] is not True:return None
        z=r['impulse']
        if (type(z) is not list or len(z)!=spec['width'] or not all(_finite(v) for v in z)
            or not 0<math.sqrt(math.fsum(v*v for v in z))<=1.000001):
            raise ContractError('multiport usage impulse')
        release=r['released']
        if (type(release) is not list or len(release)!=n or release!=r['candidate'] or not all(_finite(v) for v in release)):
            raise ContractError('multiport usage release')
        revision,digest=social_revisions.historical(chain,r)
        c=r['contributions'];m=r['marginal'];w=r['without'];u=r['utility']
        if (type(c) is not dict or type(m) is not dict or type(w) is not dict
            or set(c)!=set(m) or set(c)!=set(w) or set(c)!=set(r['members']) or not set(c)<=set(revision['cores'])
            or not _finite(u) or not -1<=u<=1
            or any(type(v) is not list or len(v)!=n or not all(_finite(x) for x in v) for v in c.values())
            or any(not _finite(v) or not -1<=v<=1 for v in m.values())):
            raise ContractError('multiport usage contribution provenance')
        for k in c:
            if (type(w[k]) is not dict or type(w[k].get('verified')) is not bool
                or not _finite(w[k].get('utility')) or not -1<=w[k]['utility']<=1
                or not math.isclose(m[k],max(-1.,min(1.,u-w[k]['utility'])),rel_tol=0,abs_tol=1e-12)):
                raise ContractError('multiport usage marginal provenance')
        if [math.fsum(v[i] for v in c.values()) for i in range(n)]!=release:
            raise ContractError('multiport usage sum')
        if any(v not in (-1.,0.,1.) for v in release) or sum(v!=0 for v in release)<2:return None
        owners={}
        for k,v in c.items():
            active=[i for i,x in enumerate(v) if x!=0]
            if not active:continue
            if len(active)!=1 or v[active[0]] not in (-1.,1.) or m[k]<=0 or w[k]['verified']:return None
            i=active[0]
            if i in owners:return None
            owners[i]=k
        if set(owners)!={i for i,v in enumerate(release) if v!=0}:return None
        tokens=unpack_ports(r['payload'],n)
        ref={'episode':episode,'receipt_sha256':receipt_sha,'population_sha256':digest,
             'contributors':{k:revision['cores'][k] for k in sorted(c)},
             'port_owners':{str(i):k for i,k in sorted(owners.items())}}
        return tokens,release,ref
    except ContractError:
        raise
    except (ValueError,TypeError,KeyError,OverflowError) as exc:
        raise ContractError('multiport usage receipt integrity') from exc

def collect_multiport(cooperation,session,episode_ids,*,port,oracle_id):
    chain=_chain(cooperation,session);spec,genesis=chain[0];n=spec['output_width']
    if (type(port) is not int or not 0<=port<n or type(episode_ids) not in (list,tuple)
        or not 4<=len(episode_ids)<=128 or len(set(episode_ids))!=len(episode_ids)):
        raise ContractError('multiport usage request')
    for s in (session,oracle_id,*episode_ids):identifier(s)
    cases=[];refs=[];seen=set()
    for ep in episode_ids:
        raw=cooperation.db.execute('SELECT spec_sha,receipt,receipt_sha FROM social_episodes_v1 WHERE session=? AND episode=?',(session,ep)).fetchone()
        if raw is None:raise ContractError('multiport usage receipt missing')
        row=_eligible(chain,session,oracle_id,ep,raw)
        if row is None or row[1][port]==0:raise ContractError('multiport usage requires active verified cooperative port')
        tokens,release,ref=row;x=tokens[port]
        if x in seen:raise ContractError('multiport usage duplicate input')
        seen.add(x);cases.append((x,int(release[port]>0)));refs.append(ref)
    if {y for _,y in cases}!={0,1}:raise ContractError('multiport usage both classes')
    return cases,{'contract':CONTRACT,'reference_abi':ABI,'session':session,'oracle_id':oracle_id,'port':port,
        'output_width':n,'population_sha256':genesis,'impulse_source_sha256':spec['impulse_source_sha256'],
        'sources':refs,'training_sha256':_hash(cases)}

def validate_multiport(cooperation,proof):
    if not isinstance(proof,dict) or proof.get('contract')!=CONTRACT or not isinstance(proof.get('sources'),list):
        raise ContractError('multiport usage proof')
    try:
        cases,current=collect_multiport(cooperation,proof['session'],[v['episode'] for v in proof['sources']],
                                        port=proof['port'],oracle_id=proof['oracle_id'])
    except (KeyError,TypeError) as exc:raise ContractError('multiport usage proof') from exc
    if current!=proof:raise ContractError('multiport usage proof changed')
    return cases

def propose_multiport_usage(cooperation,encoder,session,*,oracle_id,scan_limit=1024,case_budget=64):
    """Same local calibration gate as v1, on each compatible active port."""
    from .fragment_adapters import FrozenPrefix
    from .local_learning import _select,_probe,_table,_persist,CONTRACT as REQUEST,MIN_PER_CLASS,CAL_PER_CLASS,MIN_CAL_PASSED
    if (not isinstance(encoder,FrozenPrefix) or type(scan_limit) is not int or not 1<=scan_limit<=4096
        or type(case_budget) is not int or not 16<=case_budget<=128 or cooperation.db.in_transaction):
        raise ContractError('multiport learning request budget')
    identifier(oracle_id);chain=_chain(cooperation,session);n=chain[0][0]['output_width']
    rows=cooperation.db.execute('SELECT episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1 WHERE session=? ORDER BY rowid DESC LIMIT ?',(session,scan_limit+1)).fetchall()
    eligible=[]
    for ep,*raw in reversed(rows[:scan_limit]):
        r=_eligible(chain,session,oracle_id,ep,raw)
        if r is not None:eligible.append((ep,r[0],r[1]))
    results=[]
    for port in range(n):
        active=[v for v in eligible if v[2][port]!=0]
        ids,coverage=_select(active,port,case_budget)
        spec={'contract':REQUEST,'reference_abi':ABI,'core':encoder.ref,'session':session,'oracle_id':oracle_id,
              'port':port,'scan_limit':scan_limit,'case_budget':case_budget,
              'coverage':{**coverage,'scanned':min(len(rows),scan_limit),'outside_window':len(rows)>scan_limit,
                          'eligible':len(eligible),'active_port_receipts':len(active)},
              'policy':{'min_per_class':MIN_PER_CLASS,'cal_per_class':CAL_PER_CLASS,'min_cal_passed':MIN_CAL_PASSED}}
        if min(coverage['class_counts'])<MIN_PER_CLASS:
            results.append({**spec,'status':'INSUFFICIENT_EVIDENCE','requested':False});continue
        cases,proof=collect_multiport(cooperation,session,ids,port=port,oracle_id=oracle_id)
        probe=_probe(encoder,cases)
        results.append({**spec,'status':'REQUESTED' if probe['requested'] else 'ABSTAINED',
                        'requested':probe['requested'],'evidence':proof,'probe':probe})
    db=cooperation.db;db.execute('BEGIN IMMEDIATE')
    try:
        _table(db)
        for r in results:
            if 'evidence' in r:validate_multiport(cooperation,r['evidence'])
        saved=[_persist(db,r) for r in results];db.commit();return saved
    except BaseException:
        db.rollback();raise
