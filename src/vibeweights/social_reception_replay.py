"""Read-only replay of neutral-start independent receiver histories.

The stored verifier judgments are inputs to this audit, not independently
verified truth. No new native inference or write to the journal.
"""
import json,math
import torch
from .dialogue_learning import require,pin
from .qwen3_fragments import _hash
from .social_native_reception import CONTRACT,INDIVIDUAL_CONTRACT,LR,features,target,combined_target
from .social_native_text import validate_reply

REPLAY='native-independent-reception-replay-v1'

PORTABLE='native-independent-reception-portable-score-replay-v1'

def check_score(recorded,w,f):
    """Conservative FP32 dot-product forward-error bound, exact operands.

    Reference sum of products in binary64, tolerance scales with absolute
    product sum and vector width. A near-zero decision is never substituted
    with a different sign. This is not a tolerance on features or weights.
    """
    require(type(recorded) in (float,int) and math.isfinite(recorded)
        and w.dtype==f.dtype==torch.float32 and w.shape==f.shape
        and w.ndim==1 and 1<=w.numel()<=260
        and bool(torch.isfinite(w).all()) and bool(torch.isfinite(f).all()),
        'bounded portable reception score')
    products=[float(a)*float(b) for a,b in zip(w.tolist(),f.tolist(),strict=True)]
    reference=math.fsum(products);mass=math.fsum(abs(p) for p in products)
    unit=2.**-24;n=2*w.numel()+2
    bound=(n*unit/(1-n*unit))*mass+ n*2.**-149
    require(abs(recorded-reference)<=bound,'portable reception score outside FP32 bound')
    return abs(recorded-float(w@f))

def audit(db,session,*,portable_scores=False):
    rows=db.execute('SELECT episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1 WHERE session=? ORDER BY rowid',(session,)).fetchall()
    require(bool(rows),'nonempty independent reception history')
    # Deliberately refuse inherited material rather than replay from an
    # invented neutral state. Seed tables are optional on older journals.
    tables={x[0] for x in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    for name in ('social_reception_seeds_v1','social_reception_seed_anchors_v1'):
        if name in tables:
            require(not db.execute('SELECT 1 FROM '+name+' WHERE session=? LIMIT 1',(session,)).fetchone(),
                'neutral-start reception replay only')
    heads={(o,rev):(ep,previous,json.loads(raw),h) for o,rev,ep,previous,raw,h in db.execute(
        'SELECT owner,revision,episode,previous,weights,sha FROM social_reception_heads_v1 WHERE session=?',(session,))}
    require(type(portable_scores) is bool,'explicit portable score policy')
    states={};seen=set();calls=updates=0;score_differences=[]
    for ep,spec,raw,h in rows:
        rec=json.loads(raw);nt=rec['native_text'];b=nt['budget']
        require(_hash(rec)==h and rec['session']==session and rec['episode']==ep and rec['spec_sha256']==spec,
            'exact reception episode')
        require(b.get('local_reception')==1 and b.get('exchange_rounds')==1 and b.get('causal_social_credit')==1
            and not any(b.get(k) for k in ('joint_social','adaptive_depth','local_communication')),
            'independent reception contract only')
        owners=sorted(rec['members']);x=nt['exchange'];rr=nt['reception'];initial=x['initial'];variants=x['variants']
        individual=bool(b.get('individual_reception_credit'))
        require(len(owners)<=2 and set(initial)==set(owners) and set(variants)==set(owners if len(owners)==2 else [])
            and set(rr['decisions'])==set(rr['evidence'])==set(variants)
            and x['decisions']==rr['decisions'] and rr['contract']==CONTRACT and rec['released'] is None,
            'exact reception coverage')
        require((rr.get('credit_contract')==INDIVIDUAL_CONTRACT) if individual else ('credit_contract' not in rr),
            'exact reception credit contract')
        active={};local={}
        for o in owners:
            validate_reply(initial[o],b['max_output_tokens'])
            if len(owners)==1:
                active[o]=initial[o];continue
            peer=next(k for k in owners if k!=o);pair=variants[o]
            require(set(pair)=={'with','without'},'exact actual receiver variants')
            for v in pair.values():validate_reply(v,b['max_output_tokens'])
            f=features(rec['impulse'],initial[o],initial[peer])
            w,rev,prior=states.get(o,(torch.zeros_like(f),0,''))
            require(w.shape==f.shape,'exact receiver feature ABI')
            score=float(w@f);d=dict(peer=peer,receive=score>=0.,score=score,revision=rev,head_sha256=prior,
                feature_sha256=pin(f.tolist()),own_sha256=pin(initial[o]),peer_sha256=pin(initial[peer]))
            if portable_scores:
                recorded=rr['decisions'][o]['score']
                error=check_score(recorded,w,f)
                require((recorded>=0.)==(score>=0.),'portable reception decision sign changed')
                if error:score_differences.append(dict(episode=ep,owner=o,field='decision',recorded=recorded,recomputed=score,absolute_error=error))
                d['score']=recorded
            require(d==rr['decisions'][o],'exact replayed reception decision')
            local[o]=(f,w,rev,prior);active[o]=pair['with' if d['receive'] else 'without']
        require(active==rec['contributions'] and rec['candidate']==sorted(v['text'] for v in active.values())
            and rec['core_calls']==len(owners)+2*len(variants),'exact actual reception selection')
        for o in sorted(variants):
            e=rr['evidence'][o];pair=e['assessments']
            require(e['fixed_other_response_sha256']==pin({k:v for k,v in active.items() if k!=o}),
                'exact fixed other receiver response')
            selected='with' if rr['decisions'][o]['receive'] else 'without'
            require(pair[selected]==dict(verified=rec['verified'],utility=rec['utility']),
                'exact selected group judgment')
            reward,reason=target(pair['with'],pair['without'])
            expected=dict(assessments=pair,target=reward,reason=reason,
                fixed_other_response_sha256=e['fixed_other_response_sha256'])
            if individual:
                single=e['individual_assessments']
                expected.update(combined_target(pair,single),individual_assessments=single)
            require(e==expected,'exact replayed reception credit')
        if b.get('semantic_feedback'):
            from .social_semantic_replay import audit_episode
            audit_episode(rec)
        if b.get('resolved_semantic_learning'):
            require(b.get('semantic_feedback')==1 and b.get('individual_reception_credit')==1,'resolved semantic learning contract')
        us=rr['updates'];eligible=[o for o in sorted(variants) if rr['evidence'][o]['target'] is not None]
        require(not us or [u['owner'] for u in us]==eligible,'all-or-none qualified reception updates')
        for u in us:
            o=u['owner'];f,w,rev,prior=local[o];reward=rr['evidence'][o]['target'];before=float(w@f)
            if portable_scores:
                error=check_score(u['before'],w,f)
                require(u['before']==rr['decisions'][o]['score'],'exact recorded update input score')
                if error:score_differences.append(dict(episode=ep,owner=o,field='before',recorded=u['before'],recomputed=before,absolute_error=error))
                before=u['before']
            new=w+LR*(reward-before)*f;weights=new.tolist()
            require(bool(torch.isfinite(new).all()),'finite replayed reception material')
            digest=pin([CONTRACT,session,o,rev+1,ep,prior,weights])
            after=float(new@f)
            if portable_scores:
                error=check_score(u['after'],new,f)
                if error:score_differences.append(dict(episode=ep,owner=o,field='after',recorded=u['after'],recomputed=after,absolute_error=error))
                after=u['after']
            require(u==dict(owner=o,revision=rev+1,sha256=digest,target=reward,before=before,after=after)
                and heads.get((o,rev+1))==(ep,prior,weights,digest),'exact replayed reception weight transition')
            states[o]=(new,rev+1,digest);seen.add((o,rev+1));updates+=1
        for o,(_,w,rev,prior) in local.items():
            if o not in states:states[o]=(w,rev,prior)
        calls+=rec['core_calls']
    require(seen==set(heads),'no unbound reception revision')
    result=dict(contract=REPLAY,session=session,episodes=len(rows),native_calls=calls,updates=updates,
        final_heads={k:dict(weights=w.tolist(),revision=rev,sha256=h) for k,(w,rev,h) in sorted(states.items())},
        original_verifier_judgments_reused=True,native_regeneration=False,semantic_truth_proven=False,release_authorized=False)
    if portable_scores:
        result.update(contract=PORTABLE,score_differences=score_differences,exact_score_replay=not score_differences,
            exact_feature_and_weight_replay=True,decision_signs_preserved=True)
    return result
