"""dev62: real generation-derived requests, strict admission, additive comparison."""
from vibeweights.coalition import Cooperation
from vibeweights.fragment_social_ports import OfflineMemo
from vibeweights.inner_span_task import InnerSpanCompetence
from vibeweights.inner_span_social import InnerSpanPortCore
from vibeweights.inner_learning import propose_inner_learning,fit_inner_request
from vibeweights.social_learning import SocialPopulation
from vibeweights.social_revisions import history
from vibeweights.usage_adapters import validate_usage
from vibeweights.local_learning import _window
from probe_real_fragment_social import Distractor, task
from latent_peer_credit_trial import assess

GEN_ORACLE='generation-utility-v1'

def multigeneration_trial(db,root,cores,inner,admitted,source_sha,held_vectors,explore_vectors,held,usage,
                          *,oracle_id,experience,second_admission,history_seed,crossed=False):
    width=len(held_vectors[0][0])
    def population(store,added=()):
        return SocialPopulation(store,[*[OfflineMemo(c) for c in cores],Distractor(),*added],
            width=width,credit_policy='isolated-activation-v2',impulse_source_sha256=source_sha)
    def candidates(store,items,prefix):
        return [InnerSpanPortCore(f'{prefix}-p{port}',InnerSpanCompetence(inner,path,evidence_store=store))
                for port,path in items]
    def heads(store):
        return store.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()
    def proof_check(store,experts):
        for c in experts:validate_usage(store,c._expert.m['usage_evidence'])
    parent=history(db.db,'source')[-1][1]
    first=candidates(db,admitted,'latent-inner')
    first_ids=tuple(c.id for c in first)
    p=population(db);old=heads(db)
    grown=p.extend('source',first,expected_sha=parent)
    first_revision=history(db.db,'source')[-1][1]
    if heads(db)!=old:raise RuntimeError('first-generation admission changed heads')
    proof_check(db,first)
    first_learning=assess(grown,'first-learn',usage,explore_vectors,oracle_id=oracle_id,
        new_ids=first_ids,learn=True,policy='counterfactual-shot-v1',
        shot_seed=history_seed,shot_mode='hybrid',balanced=True)
    # This independent oracle namespace isolates the later experience
    # corpus from initial training and all previous calibration/admission.
    # No expert is forced into a group; only the ordinary local mechanisms.
    rows=[]
    if len(experience[0])!=len(experience[1]):raise RuntimeError('experience pair mismatch')
    pair_counts={phase:{f'{a}{b}':0 for a in (0,1) for b in (0,1)} for phase in ('natural','hybrid')}
    if crossed and (len(experience[0])%4 or any(y!=1-i%2 for group in experience for i,(_,y) in enumerate(group))):
        raise RuntimeError('crossed experience fixture must be alternating balanced blocks')
    for phase in ('natural','hybrid'):
        permutation=(0,2,3,1) if phase=='natural' else (1,3,2,0)
        for i,a in enumerate(experience[0]):
            j=4*(i//4)+permutation[i%4] if crossed else (i+5)%len(experience[1])
            b=experience[1][j]
            pair_counts[phase][f'{a[1]}{b[1]}']+=1
            _,payload,oracle,_=task(2,a,b)
            shots=int(phase=='hybrid' and i%4==0)
            r=grown.run('source',f'gen1-{phase}-{i}',explore_vectors[2][i%len(explore_vectors[2])],
                payload,oracle,oracle_id=GEN_ORACLE,learn=True,shots=shots,empty_shots=1-shots,
                shot_recall=True,seed=history_seed*1000+i,proposal_policy='learned-deference-v2',
                peer_credit_policy='counterfactual-shot-v1')
            helpful=[k for k in first_ids if k in r['members'] and r['marginal'][k]>0]
            rows.append({'episode':r['episode'],'phase':phase,'verified':r['verified'],
                'helpful_first_generation':helpful,'core_calls':r['core_calls'],'shots':len(r['shot_ids']),
                **({'label_pair':f'{a[1]}{b[1]}'} if crossed else {})})
    if crossed and any(len(set(v.values()))!=1 for v in pair_counts.values()):raise RuntimeError('crossed label imbalance')
    proof_check(db,first)
    eligible,counts=_window(db,'source',GEN_ORACLE,1024,generation_parent_sha=parent)
    expected={r['episode'] for r in rows if r['verified'] and r['helpful_first_generation']}
    if {r[0] for r in eligible}!=expected:raise RuntimeError('generation provenance filter mismatch')
    requests=propose_inner_learning(db,inner,'source',oracle_id=GEN_ORACLE,generation_parent_sha=parent)
    result={'status':'NO_SECOND_GENERATION_ADMISSION','parent_sha':parent,'first_revision_sha':first_revision,
        'first_experts':list(first_ids),'first_learning':first_learning,'experience':rows,
        'eligible_generation_receipts':len(eligible),'coverage':counts,'second_requests':requests,
        'second_candidates':{},'second_admitted':[]}
    if crossed:
        result['experience_pairing']={'policy':'crossed-v1','counts':pair_counts,
            'eligible_by_pair':{k:sum(r['verified'] and bool(r['helpful_first_generation']) and r['label_pair']==k for r in rows) for k in ('00','01','10','11')}}
    accepted=[]
    for req in requests:
        if req['status']!='REQUESTED':continue
        port=req['port'];out=root/f'generation2-p{port}'
        spec=fit_inner_request(db,inner,req['id'],second_admission[port],
            holdout_oracle='generation2-admission-v1',output=out)
        r={'request_id':req['id'],'manifest':spec,'reloaded_passed':None}
        if spec['report']['admitted']:
            c=InnerSpanCompetence(inner,out,evidence_store=db)
            r['reloaded_passed']=sum(c.predict(x)==y for x,y in second_admission[port])
            if r['reloaded_passed']==len(second_admission[port]):accepted.append((port,out))
        result['second_candidates'][str(port)]=r
    result['second_admitted']=[f'generation2-p{port}' for port,_ in accepted]
    if not accepted:return result
    # Same committed state after first-generation usage and local requests.
    control_path=root/'generation2-control.sqlite'
    if control_path.exists():raise RuntimeError('generation control exists')
    control=Cooperation(control_path)
    try:
        db.db.backup(control.db)
        if heads(db)!=heads(control) or history(control.db,'source')[-1][1]!=first_revision:
            raise RuntimeError('generation matched genesis mismatch')
        q=population(control,candidates(control,admitted,'latent-inner'))
        before=assess(grown,'gen2-before',held,held_vectors,oracle_id=oracle_id,balanced=True)
        other_before=assess(q,'gen2-before',held,held_vectors,oracle_id=oracle_id,balanced=True)
        if before!=other_before:raise RuntimeError('generation baseline mismatch')
        second=candidates(db,accepted,'generation2')
        second_ids=tuple(c.id for c in second);old=heads(db)
        expanded=grown.extend('source',second,expected_sha=first_revision)
        if heads(db)!=old:raise RuntimeError('second admission changed existing heads')
        second_revision=history(db.db,'source')[-1][1]
        proof_check(db,[*first,*second])
        neutral=assess(expanded,'gen2-neutral',held,held_vectors,oracle_id=oracle_id,new_ids=second_ids,balanced=True)
        other_neutral=assess(q,'gen2-neutral',held,held_vectors,oracle_id=oracle_id,balanced=True)
        if neutral['new_evaluations'] or any(neutral[k]!=other_neutral[k] for k in ('passed','by_goal','core_calls')):
            raise RuntimeError('second generation not neutral at admission')
        training=assess(expanded,'gen2-learn',usage,explore_vectors,oracle_id=oracle_id,new_ids=second_ids,
            learn=True,policy='counterfactual-shot-v1',shot_mode='hybrid',shot_seed=history_seed,balanced=True)
        other_training=assess(q,'gen2-learn',usage,explore_vectors,oracle_id=oracle_id,
            learn=True,policy='counterfactual-shot-v1',shot_mode='hybrid',shot_seed=history_seed,balanced=True)
        proof_check(db,[*first,*second])
        # Fresh handles and evidence revalidation in both arms after commits.
        del q,expanded,grown,first,second
        reopened=Cooperation(root/'usage.sqlite');other=Cooperation(control_path)
        try:
            experts=[*candidates(reopened,admitted,'latent-inner'),*candidates(reopened,accepted,'generation2')]
            control_experts=candidates(other,admitted,'latent-inner')
            proof_check(reopened,experts);proof_check(other,control_experts)
            if history(reopened.db,'source')[-1][1]!=second_revision:raise RuntimeError('generation revision lost')
            p=population(reopened,experts);q=population(other,control_experts)
            frozen=heads(reopened);control_frozen=heads(other)
            after=assess(p,'gen2-after',held,held_vectors,oracle_id=oracle_id,new_ids=second_ids,balanced=True)
            after_rescue=assess(p,'gen2-rescue',held,held_vectors,oracle_id=oracle_id,new_ids=second_ids,balanced=True,eval_empty=1)
            other_after=assess(q,'gen2-after',held,held_vectors,oracle_id=oracle_id,balanced=True)
            other_rescue=assess(q,'gen2-rescue',held,held_vectors,oracle_id=oracle_id,balanced=True,eval_empty=1)
            if heads(reopened)!=frozen or heads(other)!=control_frozen:raise RuntimeError('generation eval mutated heads')
            proof_check(reopened,experts)
        finally:reopened.close();other.close()
        result.update(status='COMPLETED',second_revision_sha=second_revision,restart_verified=True,
            old_heads_unchanged_at_admission=True,
            grown={'before':before,'neutral':neutral,'exploration':training,'after':after,'after_rescue':after_rescue},
            control={'before':other_before,'neutral':other_neutral,'exploration':other_training,'after':other_after,'after_rescue':other_rescue})
    finally:control.close()
    return result
