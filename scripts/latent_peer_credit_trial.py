"""dev54: four-arm local causal partner credit and experience order comparison."""
from vibeweights.coalition import Cooperation
from vibeweights.fragment_social_ports import OfflineMemo
from vibeweights.inner_span_task import InnerSpanCompetence
from vibeweights.inner_span_social import InnerSpanPortCore
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_revisions import history
from vibeweights.usage_adapters import validate_usage
from probe_real_fragment_social import Distractor, task

CREDIT_INSTRUCTIONS=[
 ['Decide if the opening narrative communicates an appreciative or critical appraisal.',
  'Infer the affective evaluation expressed by the speaker in the initial excerpt.',
  'Is the first description a favorable assessment or an unfavorable one?',
  'Classify the appraisal conveyed by the writer of passage A.'],
 ['Does the closing utterance ask the listener to supply information?',
  'Determine whether the second excerpt makes an inquiry or conveys a statement.',
  'Identify if the last message is expressed in question form.',
  'Classify passage B by its assertion or interrogation function.'],
 ['Infer the affective appraisal in passage A and the assertion or interrogation function in passage B.',
  'Assess whether the opening narrative is approving and the closing utterance asks the listener for information.',
  'Classify the first description as favorable or unfavorable and the second as an inquiry or statement.',
  'Decide the initial writer’s appraisal together with the question form of the last message.']]
CREDIT_TEXTS=[
 [('The embroidery lesson was an absolute delight.',1),('The embroidery lesson was a complete disaster.',0),
  ('The canoe trip was wonderfully relaxing.',1),('The canoe trip was an exhausting nightmare.',0),
  ('The cobbler restored the boots beautifully.',1),('The cobbler ruined the leather boots.',0),
  ('The museum volunteer was incredibly thoughtful.',1),('The museum volunteer behaved offensively.',0)],
 [('Where did you put the striped umbrella?',1),('The striped umbrella is in the closet.',0),
  ('Has the seamstress shortened the sleeves?',1),('The seamstress shortened the sleeves.',0),
  ('Can we repair the wooden gate tomorrow?',1),('We repaired the wooden gate yesterday.',0),
  ('Which drawer holds the copper screws?',1),('The upper drawer holds the copper screws.',0)]]
SETTINGS={
    'legacy-block':('legacy-v1',False),
    'causal-block':('counterfactual-shot-v1',False),
    'legacy-interleaved':('legacy-v1',True),
    'causal-interleaved':('counterfactual-shot-v1',True),
}


def assess(pop,prefix,data,vectors,*,oracle_id,new_ids=(),learn=False,policy='legacy-v1',interleave=False,shot_seed=0,shot_mode='unconditional',eval_empty=0,balanced=False):
    if balanced and not learn:
        permutation=[k+j for k in range(0,len(data[1]),4) for j in (0,2,3,1)]
        if len(permutation)!=len(data[1]) or len(data[0])!=len(data[1]):raise RuntimeError('balanced pair bounds')
        pairs=list(zip(data[0],[data[1][i] for i in permutation]))
    else:pairs=list(zip(*data))
    order=[(g,i) for i in range(len(pairs)) for g in range(3)] if interleave else [(g,i) for g in range(3) for i in range(len(pairs))]
    rows=[]
    if shot_mode not in ('unconditional','empty','hybrid','shadow','paired-shadow'):raise RuntimeError('unknown shot mode')
    for n,(goal,i) in enumerate(order):
        _,payload,oracle,_=task(goal,*pairs[i])
        shots=int(learn and (shot_mode=='unconditional' or (shot_mode=='hybrid' and n%4==0)))
        empty_shots=int(learn and not shots) if learn else eval_empty
        index=i//2 if balanced and not learn else i
        r=pop.run('source',f'{prefix}-{goal}-{i}',vectors[goal][index%len(vectors[goal])],
            payload,oracle,oracle_id=oracle_id,learn=learn,shots=shots,empty_shots=empty_shots,
            shot_recall=bool(shots or empty_shots),seed=shot_seed*1000+i,proposal_policy='learned-deference-v2',
            peer_credit_policy=policy if learn else 'legacy-v1',local_probe=learn and shot_mode in ('shadow','paired-shadow'),
            local_probe_pair=learn and shot_mode=='paired-shadow')
        rows.append({'goal':goal,'case':i,'verified':r['verified'],
            'members':r['members'],'evaluated':r['evaluated_members'],'self_activated':r['self_activated'],
            'core_calls':r['core_calls'],'oracle_calls':r['oracle_calls'],
            'events':r['events'],'candidate':r['candidate'],'released':r['released'],
            'conflict':bool(r['proposal_coordination']['conflicts']),
            'yielded':r['peer_deference']['yielded'],'shot_ids':r['shot_ids'],
            'updates':r['updates'],'marginal':r['marginal'],'without':r['without'],
            **({'empty_triggered':bool(r.get('empty_shots',{}).get('triggered')),
                'local_probe':r.get('local_probe')} if balanced else {})})
    def count_new(key):return sum(c in row[key] for row in rows for c in new_ids)
    def extra_single(row):
        return (row['goal']==0 and row['candidate'][1]!=0) or (row['goal']==1 and row['candidate'][0]!=0)
    return {'cases':len(rows),'passed':sum(r['verified'] for r in rows),
        'by_goal':{str(g):sum(r['verified'] for r in rows if r['goal']==g) for g in range(3)},
        'core_calls':sum(r['core_calls'] for r in rows),'oracle_calls':sum(r['oracle_calls'] for r in rows),
        'new_contributions':count_new('members'),'new_evaluations':count_new('evaluated'),
        'new_by_id':{c:sum(c in r['members'] for r in rows) for c in new_ids},
        'conflicts':sum(r['conflict'] for r in rows),'no_activation':sum(not r['self_activated'] for r in rows),
        'extra_single_port':sum(extra_single(r) for r in rows),
        'positive_peer_updates':sum(bool(v['peer']) and v['reward']>0 for r in rows for v in r['updates']),
        'negative_peer_updates':sum(bool(v['peer']) and v['reward']<0 for r in rows for v in r['updates']),
        'saved_calls':sum(len(set(r['yielded'])-set(r['evaluated'])-{(r.get('local_probe') or {}).get('owner')}) for r in rows),
        **({'shots_used':sum(len(r['shot_ids']) for r in rows),
            'empty_triggered':sum(r['empty_triggered'] for r in rows),
            'verified_empty':sum(r['verified'] and r['empty_triggered'] for r in rows),
            'shadow_probes':sum(bool((r['local_probe'] or {}).get('owner')) for r in rows),
            'new_shadow_probes':sum((r['local_probe'] or {}).get('owner') in new_ids for r in rows),
            'positive_shadow_probes':sum(((r['local_probe'] or {}).get('observation') or {}).get('credit',0)>0 for r in rows),
            'shadow_pair_assessments':sum(((r['local_probe'] or {}).get('pair') or {}).get('assessment') is not None for r in rows),
            'shadow_pair_credited':sum(bool(((r['local_probe'] or {}).get('pair') or {}).get('credited')) for r in rows)} if balanced else {}),'rows':rows}


def credit_trial(db,root,cores,inner,admitted,source_sha,held_vectors,explore_vectors,held,usage,*,oracle_id,replication_seed=None,combined=False,shadow=False,pair_shadow=False):
    width=len(held_vectors[0][0])
    def population(store,added=()):
        return SocialPopulation(store,[*[OfflineMemo(c) for c in cores],Distractor(),*added],
            width=width,credit_policy='isolated-activation-v2',impulse_source_sha256=source_sha)
    def candidates(store):
        return [InnerSpanPortCore(f'latent-inner-p{port}',
                    InnerSpanCompetence(inner,path,evidence_store=store)) for port,path in admitted]
    def heads(store):
        return store.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()
    def check_proofs(store,added):
        for c in added:validate_usage(store,c._expert.m['usage_evidence'])
    genesis=history(db.db,'source')[-1][1];original_heads=heads(db)
    arms={};baseline=None;neutral_baseline=None
    settings=SETTINGS if replication_seed is None else {
        'control-legacy':('legacy-v1',False),'control-causal':('counterfactual-shot-v1',False),
        'grown-legacy':('legacy-v1',False),'grown-causal':('counterfactual-shot-v1',False)}
    if combined:
        if replication_seed is None:raise RuntimeError('combined trial seed required')
        settings={f'{population}-{mode}':('counterfactual-shot-v1',False)
            for population in ('control','grown') for mode in ('unconditional','empty','hybrid')}
    if shadow:
        if not combined:raise RuntimeError('shadow trial requires combined settings')
        settings={f'{population}-{mode}':('counterfactual-shot-v1',False)
            for population in ('control','grown') for mode in ('empty','hybrid','shadow')}
    if pair_shadow:
        if not shadow:raise RuntimeError('paired shadow requires shadow settings')
        settings={f'{population}-{mode}':('counterfactual-shot-v1',False)
            for population in ('control','grown') for mode in ('empty','shadow','paired-shadow')}
    shot_seed=0 if replication_seed is None else replication_seed
    for name,(policy,interleave) in settings.items():
        grow=not name.startswith('control-')
        shot_mode=name.split('-',1)[1] if combined else 'unconditional'
        path=root/f'credit-{name}.sqlite'
        if path.exists():raise RuntimeError('credit arm already exists')
        store=Cooperation(path)
        try:
            db.db.backup(store.db)
            if history(store.db,'source')[-1][1]!=genesis or heads(store)!=original_heads:
                raise RuntimeError('credit arm genesis mismatch')
            p=population(store)
            before=assess(p,'credit-before',held,held_vectors,oracle_id=oracle_id,balanced=combined)
            if baseline is None:baseline=before
            elif before!=baseline:raise RuntimeError('credit matched baseline mismatch')
            added=candidates(store) if grow else [];new_ids=tuple(c.id for c in added)
            old_heads=heads(store)
            grown=p.extend('source',added,expected_sha=genesis) if grow else p
            if heads(store)!=old_heads:raise RuntimeError('credit admission changed old heads')
            check_proofs(store,added)
            neutral=assess(grown,'credit-neutral',held,held_vectors,oracle_id=oracle_id,new_ids=new_ids,balanced=combined)
            if neutral['new_evaluations']:raise RuntimeError('nonneutral new experts')
            if any(neutral[k]!=before[k] for k in ('passed','by_goal','core_calls')):
                raise RuntimeError('credit neutral admission changed baseline')
            comparable={k:v for k,v in neutral.items() if k not in ('new_by_id','rows')}
            if neutral_baseline is None:neutral_baseline=comparable
            elif comparable!=neutral_baseline:raise RuntimeError('credit neutral arms mismatch')
            exploration=assess(grown,'credit-explore',usage,explore_vectors,oracle_id=oracle_id,
                new_ids=new_ids,learn=True,policy=policy,interleave=interleave,shot_seed=shot_seed,shot_mode=shot_mode,balanced=combined)
            check_proofs(store,added)
            revision=history(store.db,'source')[-1][1]
            del grown,p,added
        finally:store.close()
        store=Cooperation(path)
        try:
            added=candidates(store) if grow else [];check_proofs(store,added)
            grown=population(store,added)
            if history(store.db,'source')[-1][1]!=revision:raise RuntimeError('credit revision lost')
            frozen=heads(store)
            after=assess(grown,'credit-after',held,held_vectors,oracle_id=oracle_id,new_ids=new_ids,balanced=combined)
            extra={}
            if combined:
                rescued=assess(grown,'credit-rescue',held,held_vectors,oracle_id=oracle_id,new_ids=new_ids,
                    balanced=True,eval_empty=1)
                if heads(store)!=frozen:raise RuntimeError('evaluation changed heads')
                extra={'after_rescue':rescued,'shot_mode':shot_mode}
            check_proofs(store,added)
            arms[name]={'before':before,'neutral':neutral,'exploration':exploration,'after':after,
                'revision_sha':revision,'restart_verified':True,'grew':grow,**extra}
            del grown,added
        finally:store.close()
    if history(db.db,'source')[-1][1]!=genesis or heads(db)!=original_heads:
        raise RuntimeError('source population mutated')
    return {'status':'COMPLETED','genesis_sha':genesis,'added':[f'latent-inner-p{port}' for port,_ in admitted],
        'old_head_rows_unchanged_at_admission':True,'replication_seed':replication_seed,'arms':arms,**({'combined':True} if combined else {}),**({'shadow':True} if shadow else {}),**({'pair_shadow':True} if pair_shadow else {})}
