"""Independent frozen group replacement audit, never an archive authority.

Compare original group vs consolidated candidate in the same learned
population context. Technical exclusion is an evaluator intervention only.
"""
import json
from .abi import ContractError
from .coalition import Cooperation
from .environment import identifier
from .qwen3_fragments import _hash
from .social_learning import SocialPopulation,AffineSocialCore
from .social_selection import _source,_metrics,MIN_FAMILIES,MIN_FAMILY_CASES

CONTRACT='consolidation-replacement-audit-v1'
MIN_CAUSAL=8

def _branch(pop,session,case,episode,exclusions,proposal_policy,recall):
    d=Cooperation()
    try:
        pop.db.backup(d.db)
        q=SocialPopulation(d,pop.cores.values(),width=pop.width,credit_policy=pop.credit_policy,
            impulse_source_sha256=pop.impulse_source_sha256,head_policy=pop.head_policy,
            reference_abi=pop.reference_abi,self_credit_policy=pop.self_credit_policy,
            experimental_policy=pop.experimental_policy)
        source=_source(q,session)
        r=q.run(session,episode,case['impulse'],case['payload'],case['oracle'],
            oracle_id=case['oracle_id'],seed=case['seed'],learn=False,recall=recall,
            proposal_policy=proposal_policy,selection_exclusions=exclusions)
        after=_source(q,session)
        if (r['historical'] or r['updates'] or source['heads_sha256']!=after['heads_sha256']
            or set(exclusions)&set(r.get('evaluated_members',r['members']))):
            raise ContractError('replacement frozen branch')
        r.pop('historical')
        return {'source':source,'receipt':r,'sha256':_hash(r)}
    finally:d.close()

def audit_replacement(pop,session,child,parents,cases,*,proposal_policy='learned-deference-v2',recall=True,allow_reference=False):
    """Report only. No mutation, selection event, promotion, or deletion."""
    from .blind_fragment import BlindFragmentCore
    from .coalition_consolidation import validate_group
    if (not isinstance(pop,SocialPopulation) or pop.db.in_transaction or type(allow_reference) is not bool
        or type(recall) is not bool or child not in pop.cores or type(parents) not in (list,tuple)
        or not 2<=len(parents)<=4 or any(type(k) is not str or k not in pop.cores or k==child for k in parents)
        or list(parents)!=sorted(set(parents)) or type(cases) not in (list,tuple) or not 8<=len(cases)<=128):
        raise ContractError('replacement audit contract')
    for k in (session,child,*parents):identifier(k)
    core=pop.cores[child]
    if isinstance(core,BlindFragmentCore):
        if core.m['creation']!='EXPERIENTIAL_CONSOLIDATION' or core.evidence_store is not pop._cooperation:
            raise ContractError('replacement consolidation provenance')
        proof=core.m['group_evidence'];validate_group(pop._cooperation,proof)
        if (proof['session']!=session or [p['owner'] for p in proof['parents']]!=list(parents)
            or any(pop.identities.get(p['owner'])!=p['artifact_sha256'] for p in proof['parents'])):
            raise ContractError('replacement parent identities')
    elif not (allow_reference and all(isinstance(pop.cores[k],AffineSocialCore) for k in (child,*parents))):
        raise ContractError('replacement requires consolidated core')
    source=_source(pop,session)
    if set((child,*parents))&set((source['residency'] or {}).get('archived',[])):
        raise ContractError('replacement requires resident comparison')
    seen=set();counts={}
    for c in cases:
        if type(c) is not dict or set(c)!={'family','impulse','payload','oracle','oracle_id','seed'} or not callable(c['oracle']):
            raise ContractError('replacement case contract')
        identifier(c['family']);identifier(c['oracle_id'])
        key=_hash(list(c['payload']))
        if key in seen:raise ContractError('replacement duplicate held input')
        seen.add(key);counts[c['family']]=counts.get(c['family'],0)+1
    if len(counts)<MIN_FAMILIES or min(counts.values())<MIN_FAMILY_CASES:
        raise ContractError('replacement family coverage')
    # Also validates all earlier learning receipts for leakage.
    metrics=_metrics(pop,session,child,seen)
    pairs=[];stats={}
    for i,c in enumerate(cases):
        ep='replace-'+_hash([source,child,list(parents),i,c['family'],list(c['payload'])])[:40]
        a=_branch(pop,session,c,ep,[child],proposal_policy,recall)
        b=_branch(pop,session,c,ep,list(parents),proposal_policy,recall)
        if a['source']!=source or b['source']!=source:raise ContractError('replacement source changed')
        pairs.append({'family':c['family'],'parents':a,'candidate':b})
        ar,br=a['receipt'],b['receipt']
        x=stats.setdefault(c['family'],{'cases':0,'parents_verified':0,'candidate_verified':0,
            'regressions':0,'utility_losses':0,'parents_core_calls':0,'candidate_core_calls':0,
            'causal_replacements':0,'parents_verified_positive':0})
        x['cases']+=1;x['parents_verified']+=int(ar['verified']);x['candidate_verified']+=int(br['verified'])
        x['regressions']+=int(ar['verified'] and not br['verified'])
        x['utility_losses']+=int(br['utility']<ar['utility']-1e-12)
        x['parents_core_calls']+=ar['core_calls'];x['candidate_core_calls']+=br['core_calls']
        actual=ar['verified'] and all(k in ar['members'] and ar['marginal'].get(k,0)>0 for k in parents)
        x['parents_verified_positive']+=int(actual)
        x['causal_replacements']+=int(actual and br['verified'] and child in br['members'] and br['marginal'].get(child,0)>0)
    causal=sum(x['causal_replacements'] for x in stats.values())
    no_loss=all(not x['regressions'] and not x['utility_losses'] for x in stats.values())
    coverage=all(x['parents_verified']>0 and x['candidate_verified']>0 for x in stats.values())
    cost_ok=all(x['candidate_core_calls']<=x['parents_core_calls'] for x in stats.values())
    saved=sum(x['parents_core_calls']-x['candidate_core_calls'] for x in stats.values())
    from .logical_workload import compare
    workload=compare(pop,pairs,'parents','candidate')
    reason=('SUBSTITUTION_EVIDENCE' if no_loss and coverage and cost_ok and workload['no_increase'] and saved>0 and causal>=MIN_CAUSAL else
            'RETAIN_PARENTS')
    report={'contract':CONTRACT,'session':session,'source':source,'child':child,'child_artifact':pop.identities[child],
            'parents':{k:pop.identities[k] for k in parents},'reference_only':allow_reference,
            'metrics':metrics,'families':stats,'pairs':pairs,'logical_workload':workload,'reason':reason,'gates':{
                'no_loss':no_loss,'coverage':coverage,'cost_ok':cost_ok,'saved_core_calls':saved,
                'logical_workload_ok':workload['no_increase'],
                'causal_replacements':causal,'min_causal_replacements':MIN_CAUSAL},
            'selection_authority':False}
    key=_hash(report);db=pop.db;db.execute('BEGIN IMMEDIATE')
    try:
        if _source(pop,session)!=source:raise ContractError('replacement source changed')
        db.execute('CREATE TABLE IF NOT EXISTS consolidation_audits_v1(id TEXT PRIMARY KEY,session TEXT NOT NULL,report TEXT NOT NULL)')
        raw=json.dumps(report,sort_keys=True,separators=(',',':'),allow_nan=False)
        db.execute('INSERT OR IGNORE INTO consolidation_audits_v1 VALUES(?,?,?)',(key,session,raw))
        if db.execute('SELECT session,report FROM consolidation_audits_v1 WHERE id=?',(key,)).fetchone()!=(session,raw):
            raise ContractError('replacement report collision')
        db.commit()
    except BaseException:db.rollback();raise
    return {'id':key,**report}
