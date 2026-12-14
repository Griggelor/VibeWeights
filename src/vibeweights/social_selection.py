"""Independent evidence-based evolutionary selection for social populations.

Trusted host evaluator, not a cognitive router. Frozen matched interventions
on exact disposable database copies, no learning or live-release changes.
Logical residency only: artifacts and historical identity remain intact.
"""
import json
import math
from .abi import ContractError
from .coalition import Cooperation
from .environment import identifier
from .qwen3_fragments import _hash
from . import social_revisions

ACTIVE='ACTIVE'
IMPORTANT='LOW_ACTIVE_IMPORTANT'
ARCHIVED='ARCHIVED'
STATES={ACTIVE,IMPORTANT,ARCHIVED}
CONTRACT='social-selection-v1'
MIN_EXPOSURE=8
MIN_FAMILY_CASES=4
MIN_FAMILIES=2
SCAN=4096

def _exists(db,name):
    return db.execute('SELECT 1 FROM sqlite_master WHERE type=? AND name=?',('table',name)).fetchone() is not None

def _schema(db):
    db.execute('''CREATE TABLE IF NOT EXISTS social_selection_reports_v1(
        id TEXT PRIMARY KEY, session TEXT NOT NULL, report TEXT NOT NULL)''')
    db.execute('''CREATE TABLE IF NOT EXISTS social_selection_events_v1(
        session TEXT NOT NULL, revision INTEGER NOT NULL, prior TEXT NOT NULL,
        event TEXT NOT NULL, sha TEXT NOT NULL, PRIMARY KEY(session,revision))''')
    db.execute('''CREATE TABLE IF NOT EXISTS social_selection_heads_v1(
        session TEXT PRIMARY KEY, revision INTEGER NOT NULL, sha TEXT NOT NULL)''')

def residency_snapshot(db,session,chain):
    """Read independent, hash-chained state; never change population identities."""
    tables=[_exists(db,n) for n in ('social_selection_events_v1','social_selection_heads_v1')]
    if not any(tables):return None
    if not all(tables):raise ContractError('selection journal missing')
    rows=db.execute('SELECT revision,prior,event,sha FROM social_selection_events_v1 WHERE session=? ORDER BY revision',(session,)).fetchall()
    head=db.execute('SELECT revision,sha FROM social_selection_heads_v1 WHERE session=?',(session,)).fetchone()
    states={};prior=''
    revisions={sha:spec for spec,sha in chain}
    for i,(rev,parent,raw,sha) in enumerate(rows,1):
        try:
            e=json.loads(raw);old=states.get(e['owner'],ACTIVE)
            if (rev!=i or parent!=prior or _hash(e)!=sha or e['contract']!=CONTRACT
                or e['session']!=session or e['revision']!=rev or e['prior']!=parent
                or e['population_sha256'] not in revisions
                or revisions[e['population_sha256']]['cores'].get(e['owner'])!=e['artifact_sha256']
                or e['old']!=old or e['target'] not in STATES or old==e['target']):
                raise ContractError('selection journal integrity')
            rr=db.execute('SELECT report FROM social_selection_reports_v1 WHERE id=? AND session=?',(e['report_id'],session)).fetchone()
            if rr is None or _hash(json.loads(rr[0]))!=e['report_id']:
                raise ContractError('selection report integrity')
            report=json.loads(rr[0])
            if report['owner']!=e['owner'] or report['proposed']!=e['target'] or report['source']['population_sha256']!=e['population_sha256']:
                raise ContractError('selection report/event mismatch')
            if revisions[e['population_sha256']].get('credit_policy')=='serial-context-four-causal-v1':
                if e['revision']==1:
                    from .serial_archive import validate_archive_event
                    validate_archive_event(db,session,e,report,states)
                else:
                    from .serial_reactivation import validate_reactivation_event
                    validate_reactivation_event(db,session,e,report,states)
            states[e['owner']]=e['target'];prior=sha
        except ContractError:raise
        except (KeyError,ValueError,TypeError) as exc:raise ContractError('selection journal integrity') from exc
    if not rows:
        if head is not None:raise ContractError('selection journal head')
        return None
    if head!=(len(rows),prior):raise ContractError('selection journal head')
    return {'revision':len(rows),'sha256':prior,
            'archived':sorted(k for k,v in states.items() if v==ARCHIVED),
            'important':sorted(k for k,v in states.items() if v==IMPORTANT)}

def _source(pop,session):
    chain=social_revisions.history(pop.db,session)
    if not chain or chain[-1][0]!=pop.spec:
        raise ContractError('selection stale population')
    if {k:c.artifact_sha256 for k,c in sorted(pop.cores.items())}!=pop.identities:
        raise ContractError('selection core identity')
    rows=pop.db.execute('SELECT DISTINCT owner,peer FROM social_heads_v1 WHERE session=? ORDER BY owner,peer',(session,)).fetchall()
    heads=[]
    for owner,peer in rows:
        if owner not in pop.cores or (peer and peer not in pop.cores):raise ContractError('selection head owner')
        _,rev,sha=pop._head(session,owner,peer);heads.append([owner,peer,rev,sha])
    count=pop.db.execute('SELECT COUNT(*) FROM social_episodes_v1 WHERE session=?',(session,)).fetchone()[0]
    tail=pop.db.execute('SELECT episode,receipt_sha FROM social_episodes_v1 WHERE session=? ORDER BY rowid DESC LIMIT 1',(session,)).fetchone()
    return {'population_sha256':chain[-1][1],'heads_sha256':_hash(heads),'episode_count':count,
            'episode_tail':list(tail) if tail else None,'residency':residency_snapshot(pop.db,session,chain)}

def _metrics(pop,session,owner,case_hashes):
    chain=social_revisions.history(pop.db,session)
    rows=pop.db.execute('SELECT episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1 WHERE session=? ORDER BY rowid DESC LIMIT ?',(session,SCAN+1)).fetchall()
    distinct=set();positive=set();evaluations=0;contributions=0;benefits=0;opportunities=0
    for ep,sha,raw,digest in rows[:SCAN]:
        r=json.loads(raw)
        if (_hash(r)!=digest or r['spec_sha256']!=sha or r['session']!=session or r['episode']!=ep):
            raise ContractError('selection history integrity')
        if 'selection_intervention' in r or not r.get('updates'):continue
        if _hash(r['payload']) in case_hashes:raise ContractError('selection holdout overlaps learning')
        spec,_=social_revisions.historical(chain,r)
        if spec['cores'].get(owner)!=pop.identities[owner] or owner in r.get('residency',{}).get('archived',[]):continue
        opportunities+=1
        evaluated=r.get('evaluated_members',r['members'])
        if owner in evaluated:
            evaluations+=1;distinct.add(_hash(r['payload']))
        if owner in r['members']:
            contributions+=1
            if r['verified'] is True and r['marginal'].get(owner,0)>0:
                benefits+=1;positive.add(_hash(r['payload']))
    # Scan any earlier learning receipts for leakage too, not just metric window.
    for ep,sha,raw,digest in rows[SCAN:]:
        r=json.loads(raw)
        if _hash(r)!=digest or r['spec_sha256']!=sha or r['episode']!=ep or r['session']!=session:
            raise ContractError('selection history integrity')
        if r.get('updates') and _hash(r['payload']) in case_hashes:raise ContractError('selection holdout overlaps learning')
    if len(rows)>SCAN:
        for ep,sha,raw,digest in pop.db.execute('SELECT episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1 WHERE session=? ORDER BY rowid DESC LIMIT -1 OFFSET ?',(session,SCAN+1)):
            r=json.loads(raw)
            if _hash(r)!=digest or r['spec_sha256']!=sha or r['episode']!=ep or r['session']!=session:
                raise ContractError('selection history integrity')
            if r.get('updates') and _hash(r['payload']) in case_hashes:raise ContractError('selection holdout overlaps learning')
    return {'window':SCAN,'truncated':len(rows)>SCAN,'opportunities':opportunities,
            'evaluations':evaluations,'distinct_evaluated_inputs':len(distinct),
            'retained_contributions':contributions,'verified_positive_contributions':benefits,
            'distinct_positive_inputs':len(positive)}

def _protected_families(pop,session,owner):
    """Retain prior independently measured removal losses, even without a transition.

    Family identity is trusted evaluator metadata, not a routing label. Old
    reports are not discarded simply because the population changed.
    """
    if not _exists(pop.db,'social_selection_reports_v1'):return []
    protected=set()
    for key,raw in pop.db.execute('SELECT id,report FROM social_selection_reports_v1 WHERE session=? ORDER BY id',(session,)):
        r=json.loads(raw)
        if _hash(r)!=key or r['contract']!=CONTRACT or r['session']!=session:
            raise ContractError('selection historical report integrity')
        if r['owner']!=owner:continue
        if r['artifact_sha256']!=pop.identities[owner]:
            raise ContractError('selection historical owner identity')
        protected.update(k for k,v in r['families'].items() if v['regressions'] or v['utility_losses'])
    return sorted(protected)


def _clone(pop,session,case,episode,intervention,proposal_policy,recall,*,native_work_budget=None,native_buffer_budget=None,text_budget=None):
    from .social_learning import SocialPopulation
    copy=Cooperation()
    try:
        pop.db.backup(copy.db)
        q=SocialPopulation(copy,pop.cores.values(),width=pop.width,credit_policy=pop.credit_policy,
            impulse_source_sha256=pop.impulse_source_sha256,head_policy=pop.head_policy,
            reference_abi=pop.reference_abi,self_credit_policy=pop.self_credit_policy,experimental_policy=pop.experimental_policy)
        before=_source(q,session)
        r=q.run(session,episode,case['impulse'],case['payload'],case['oracle'],
            oracle_id=case['oracle_id'],seed=case['seed'],learn=False,recall=recall,
            proposal_policy=proposal_policy,selection_intervention=intervention,
            native_work_budget=native_work_budget,native_buffer_budget=native_buffer_budget,
            **({'text_budget':text_budget} if text_budget is not None else {}))
        after=_source(q,session)
        if r['historical'] or r['updates'] or before['heads_sha256']!=after['heads_sha256']:
            raise ContractError('selection frozen intervention')
        r.pop('historical')
        return {'receipt':r,'sha256':_hash(r),'source':before}
    finally:copy.close()

def evaluate_selection(pop,session,owner,cases,*,dependencies_clear,proposal_policy='learned-deference-v2',recall=True,
                       native_work_budget=None,native_buffer_budget=None,text_budget=None):
    """Compute recommendation from actual matched executions, persist only report.

    Cases are trusted, independently held task families with independent oracle.
    Family names are evaluator metadata only. Every pair starts at the same
    exact database state and uses the same episode ID, seed and numeric input.
    Neither branch can train or affect live runtime history.
    """
    text_mode=getattr(pop,'credit_policy',None)=='native-text-social-v1'
    if text_mode:
        from .social_native_text import normalize_budget,question
        if proposal_policy!='additive-v1' or native_work_budget is not None or native_buffer_budget is not None:
            raise ContractError('native text selection requires its explicit experimental evidence contract')
        text_budget=normalize_budget(text_budget)
        if text_budget.get('local_communication') or text_budget.get('local_reception'):raise ContractError('adaptive social selection evidence not yet supported')
    elif text_budget is not None:raise ContractError('text selection budget requires native text policy')
    if getattr(pop,'credit_policy',None) in ('serial-causal-v1','serial-multiport-causal-v1','serial-consent-causal-v1','serial-context-causal-v1','serial-context-four-causal-v1','serial-context-acquired-experiment-v1'):raise ContractError('serial causal selection not yet supported')
    from .social_learning import SocialPopulation
    if (not isinstance(pop,SocialPopulation) or pop.db.in_transaction or owner not in pop.cores
        or type(dependencies_clear) is not bool or type(recall) is not bool
        or type(cases) not in (list,tuple) or not 8<=len(cases)<=128):
        raise ContractError('selection evaluation contract')
    identifier(session);identifier(owner)
    if (native_work_budget is None)!=(native_buffer_budget is None):
        raise ContractError('selection requires both native budgets')
    if native_work_budget is not None:
        from .native_work_budget import normalize as normalize_work
        from .native_buffer_budget import normalize as normalize_buffers
        native_work_budget=normalize_work(native_work_budget)
        native_buffer_budget=normalize_buffers(native_buffer_budget)
    source=_source(pop,session);state=source['residency'] or {}
    if text_mode and state:raise ContractError('experimental text residency not yet supported')
    old=ARCHIVED if owner in state.get('archived',[]) else IMPORTANT if owner in state.get('important',[]) else ACTIVE
    seen=set();families={}
    for c in cases:
        if type(c) is not dict or set(c)!={'family','impulse','payload','oracle','oracle_id','seed'} or not callable(c['oracle']):
            raise ContractError('selection case contract')
        identifier(c['family']);identifier(c['oracle_id'])
        key=_hash(question(c['payload']) if text_mode else list(c['payload']))
        if key in seen:raise ContractError('selection duplicate held input')
        seen.add(key);families[c['family']]=families.get(c['family'],0)+1
    if len(families)<MIN_FAMILIES or min(families.values())<MIN_FAMILY_CASES:
        raise ContractError('selection insufficient family coverage')
    metrics=_metrics(pop,session,owner,seen)
    protected=_protected_families(pop,session,owner)
    pairs=[]
    for i,c in enumerate(cases):
        ep='select-'+_hash([source,owner,i,c['family'],c['payload'] if text_mode else list(c['payload'])])[:40]
        # Include/exclude the same owner regardless of current residency.
        a=_clone(pop,session,c,ep,(owner,'include'),proposal_policy,recall,
                 native_work_budget=native_work_budget,native_buffer_budget=native_buffer_budget,
                 **({'text_budget':text_budget} if text_mode else {}))
        b=_clone(pop,session,c,ep,(owner,'exclude'),proposal_policy,recall,
                 native_work_budget=native_work_budget,native_buffer_budget=native_buffer_budget,
                 **({'text_budget':text_budget} if text_mode else {}))
        if a['source']!=source or b['source']!=source:raise ContractError('selection source changed')
        pairs.append({'family':c['family'],'included':a,'excluded':b})
    stats={};text_stats={}
    for row in pairs:
        a,b=row['included']['receipt'],row['excluded']['receipt']
        x=stats.setdefault(row['family'],{'cases':0,'included_verified':0,'excluded_verified':0,
            'regressions':0,'improvements':0,'utility_losses':0,'utility_gains':0,
            'included_core_calls':0,'excluded_core_calls':0,'included_owner_evaluations':0})
        x['cases']+=1;x['included_verified']+=int(a['verified']);x['excluded_verified']+=int(b['verified'])
        x['regressions']+=int(a['verified'] and not b['verified']);x['improvements']+=int(b['verified'] and not a['verified'])
        x['utility_losses']+=int(b['utility']<a['utility']-1e-12);x['utility_gains']+=int(a['utility']<b['utility']-1e-12)
        x['included_core_calls']+=a['core_calls'];x['excluded_core_calls']+=b['core_calls']
        x['included_owner_evaluations']+=int(owner in a.get('evaluated_members',a['members']))
        if text_mode:
            t=text_stats.setdefault(row['family'],dict(included_output_tokens=0,excluded_output_tokens=0,
                included_prefix_tokens=0,excluded_prefix_tokens=0))
            for name,receipt in (('included',a),('excluded',b)):
                if receipt['native_text']['budget']!=text_budget or receipt['released'] is not None:
                    raise ContractError('selection exact native text budget and no release')
                t[name+'_output_tokens']+=receipt['native_text']['actual_output_tokens']
                t[name+'_prefix_tokens']+=receipt['native_text'].get('actual_prefix_tokens',
                    sum(v['prefix_tokens'] for v in receipt['contributions'].values()))
                if text_budget.get('exchange_rounds',0) in (1,2) and ('exchange' not in receipt['native_text'] or
                        receipt['core_calls']!=receipt['native_text']['planned_native_calls'] or
                        'actual_prefix_tokens' not in receipt['native_text']):
                    raise ContractError('selection complete recomputed exchange work required')
    loss=any(x['regressions'] or x['utility_losses'] for x in stats.values())
    gain=any(x['improvements'] or x['utility_gains'] for x in stats.values())
    coverage=all(x['included_verified']>0 and x['excluded_verified']>0 for x in stats.values())
    missing_protected=sorted(set(protected)-set(stats))
    cost_ok=all(x['excluded_core_calls']<=x['included_core_calls'] for x in stats.values())
    workload=None
    if pop.experimental_policy is not None:
        from .logical_workload import compare
        workload=compare(pop,pairs,'included','excluded')
    work_ok=workload is None or workload['no_increase']
    text_work_ok=all(t['excluded_output_tokens']<=t['included_output_tokens'] and
                     t['excluded_prefix_tokens']<=t['included_prefix_tokens'] for t in text_stats.values())
    if text_mode:work_ok=work_ok and text_work_ok
    enough=metrics['distinct_evaluated_inputs']>=MIN_EXPOSURE
    if text_mode:enough=enough and all(x['included_owner_evaluations']>0 for x in stats.values())
    rare=4*metrics['evaluations']<=max(1,metrics['opportunities'])
    proposed=old;reason='RETAIN'
    if old==ARCHIVED:
        if loss and not gain and dependencies_clear:
            proposed=IMPORTANT if rare else ACTIVE;reason='REACTIVATE_VERIFIED_BENEFIT'
    elif loss:
        if rare:proposed=IMPORTANT;reason='PROTECT_RARE_CONTRIBUTION'
        else:proposed=ACTIVE;reason='PROTECT_CONTRIBUTION'
    elif enough and coverage and dependencies_clear and cost_ok and work_ok and not missing_protected:
        proposed=ARCHIVED;reason='ARCHIVE_NO_MEASURED_LOSS'
    elif missing_protected:reason='MISSING_PREVIOUSLY_PROTECTED_FAMILIES'
    elif not cost_ok:reason='EXCLUSION_INCREASES_CORE_CALLS'
    elif not work_ok:reason='EXCLUSION_WORKLOAD_UNVERIFIED_OR_INCREASED'
    else:reason='INSUFFICIENT_EXPOSURE_COVERAGE_OR_DEPENDENCIES'
    report={'contract':CONTRACT,'session':session,'owner':owner,'artifact_sha256':pop.identities[owner],
        'source':source,'old':old,'proposed':proposed,'reason':reason,'policy':{'min_exposure':MIN_EXPOSURE,
        'min_families':MIN_FAMILIES,'min_family_cases':MIN_FAMILY_CASES,'scan':SCAN},
        'dependencies_clear_host_attested':dependencies_clear,'metrics':metrics,'families':stats,'pairs':pairs,
        'retention_policy':{'protected_families':protected,'missing_protected_families':missing_protected,
                            'no_core_call_increase':cost_ok}}
    if workload is not None:report['logical_workload']=workload
    if text_mode:report['native_text_evidence']=dict(budget=text_budget,families=text_stats,
        no_logical_token_increase=text_work_ok,residency_change_authorized=False,
        actual_memory_or_latency_measured=False,independent_semantic_verifier_host_attested=True)
    if native_work_budget is not None:report['native_budgets']={'work':native_work_budget,'buffers':native_buffer_budget}
    key=_hash(report);db=pop.db;db.execute('BEGIN IMMEDIATE')
    try:
        if _source(pop,session)!=source:raise ContractError('selection source changed')
        _schema(db);raw=json.dumps(report,sort_keys=True,separators=(',',':'),allow_nan=False)
        db.execute('INSERT OR IGNORE INTO social_selection_reports_v1 VALUES(?,?,?)',(key,session,raw))
        row=db.execute('SELECT session,report FROM social_selection_reports_v1 WHERE id=?',(key,)).fetchone()
        if row!=(session,raw):raise ContractError('selection report collision')
        db.commit()
    except BaseException:db.rollback();raise
    return {'id':key,**report}

def apply_selection(pop,session,report_id,*,expected_revision):
    """Separate authorized selection; no learning, replacement, or file deletion."""
    if getattr(pop,'credit_policy',None)=='native-text-social-v1':raise ContractError('experimental native text selection is evidence-only')
    if getattr(pop,'credit_policy',None) in ('serial-causal-v1','serial-multiport-causal-v1','serial-consent-causal-v1','serial-context-causal-v1','serial-context-four-causal-v1','serial-context-acquired-experiment-v1'):raise ContractError('serial causal selection not yet supported')
    identifier(session);identifier(report_id)
    db=pop.db
    if db.in_transaction or type(expected_revision) is not int or expected_revision<0 or not _exists(db,'social_selection_reports_v1'):
        raise ContractError('selection apply contract')
    db.execute('BEGIN IMMEDIATE')
    try:
        row=db.execute('SELECT report FROM social_selection_reports_v1 WHERE id=? AND session=?',(report_id,session)).fetchone()
        if row is None:raise ContractError('selection report missing')
        r=json.loads(row[0]);source=_source(pop,session)
        if (_hash(r)!=report_id or r['contract']!=CONTRACT or r['session']!=session
            or r['source']!=source or r['artifact_sha256']!=pop.identities.get(r['owner'])
            or (source['residency'] or {}).get('revision',0)!=expected_revision):
            raise ContractError('selection stale evidence')
        if r['old']==r['proposed'] or r['proposed'] not in STATES:raise ContractError('selection no transition')
        if r['proposed']==ARCHIVED:
            # Recheck reports added after evaluation, even when no episode
            # or population revision changed. A stale coverage set cannot
            # override newly documented required competence.
            if set(_protected_families(pop,session,r['owner']))-set(r['families']):
                raise ContractError('selection stale protected family coverage')
            if not r.get('retention_policy',{}).get('no_core_call_increase'):
                raise ContractError('selection archive requires new retention report')
            if pop.experimental_policy is not None and not r.get('logical_workload',{}).get('no_increase'):
                raise ContractError('selection archive requires complete workload evidence')
        prior=(source['residency'] or {}).get('sha256','');rev=expected_revision+1
        e={'contract':CONTRACT,'session':session,'revision':rev,'prior':prior,'owner':r['owner'],
           'artifact_sha256':r['artifact_sha256'],'population_sha256':source['population_sha256'],
           'old':r['old'],'target':r['proposed'],'report_id':report_id}
        sha=_hash(e)
        db.execute('INSERT INTO social_selection_events_v1 VALUES(?,?,?,?,?)',(session,rev,prior,json.dumps(e,sort_keys=True),sha))
        db.execute('INSERT INTO social_selection_heads_v1 VALUES(?,?,?) ON CONFLICT(session) DO UPDATE SET revision=excluded.revision,sha=excluded.sha',(session,rev,sha))
        snapshot=residency_snapshot(db,session,social_revisions.history(db,session))
        db.commit();return snapshot
    except BaseException:db.rollback();raise
