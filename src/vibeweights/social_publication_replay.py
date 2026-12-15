"""Read-only chronological replay of independent local publication learning.

This audits the recorded numerical learning contract, not the semantic truth
of verifier labels. No native regeneration, database writes or new selection.
Only the neutral-start independent (not joint exchange) reference contract
with at most two exposed owners is accepted.
"""
import json
import torch
from .dialogue_learning import require,pin
from .qwen3_fragments import _hash
from .social_native_communication import CONTRACT as HEAD_CONTRACT,feature,LR
from .social_native_maturation import targets
CONTRACT='native-independent-publication-replay-v1'

PORTABLE='native-independent-publication-portable-score-replay-v1'

def audit(db,session,*,portable_scores=False):
    rows=db.execute('SELECT episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1 WHERE session=? ORDER BY rowid',(session,)).fetchall()
    require(bool(rows),'nonempty independent publication history')
    require(type(portable_scores) is bool,'explicit portable score policy')
    from .social_reception_replay import check_score
    states={};seen=set();count=0;native_calls=0;observations={};score_differences=[]
    from .social_publication_stratified import fit,SCAN
    table=db.execute('SELECT owner,revision,episode,previous,weights,sha FROM social_communication_heads_v1 WHERE session=?',(session,)).fetchall()
    heads={(o,rev):(ep,previous,json.loads(raw),h) for o,rev,ep,previous,raw,h in table}
    require(len(heads)==len(table),'unique stored publication revisions')
    for ep,spec,raw,h in rows:
        rec=json.loads(raw)
        require(_hash(rec)==h and rec['session']==session and rec['episode']==ep
            and rec['spec_sha256']==spec,'exact publication episode')
        nt=rec['native_text'];budget=nt['budget']
        require(budget.get('local_communication')==1 and budget.get('causal_social_credit')==1
            and not budget.get('joint_social') and not budget.get('exchange_rounds')
            and not budget.get('adaptive_depth') and not budget.get('semantic_feedback'),
            'independent publication contract only')
        comm=nt['communication'];proposals=rec['contributions'];owners=sorted(proposals)
        require(len(owners)<=2 and owners==sorted(rec['members']) and rec['core_calls']==len(owners)
            and set(comm['decisions'])==set(comm['evidence'])==set(owners)
            and comm['contract']==HEAD_CONTRACT and comm['all_decisions_before_oracle']
            and comm['counterfactual_private_proposals_not_published'] and rec['released'] is None,
            'exact recorded independent publication coverage')
        local={};published=[]
        for o in owners:
            x=feature(rec['impulse'],proposals[o])
            w,rev,prior=states.get(o,(torch.zeros_like(x),0,''))
            require(w.shape==x.shape,'same owner feature ABI')
            score=float(w@x)
            expected=dict(score=score,publish=score>=0.,revision=rev,head_sha256=prior,
                feature_sha256=pin(x.tolist()),proposal_sha256=pin(proposals[o]))
            if portable_scores:
                recorded=comm['decisions'][o]['score'];error=check_score(recorded,w,x)
                require((recorded>=0.)==(score>=0.),'portable publication decision sign changed')
                if error:score_differences.append(dict(episode=ep,owner=o,field='decision',recorded=recorded,recomputed=score,absolute_error=error))
                expected['score']=recorded
            require(comm['decisions'][o]==expected,'exact replayed pre-feedback publication decision')
            local[o]=(x,w,rev,prior)
            if expected['publish']:published.append(o)
        require(comm['published']==published and comm['withheld']==sorted(set(owners)-set(published))
            and rec['candidate']==sorted(proposals[o]['text'] for o in published),
            'exact published candidate')
        # In a two-owner group every toggle is one of the recorded actual
        # empty/singleton/all-subgroup evaluations, not a second model call.
        values={():nt['empty'],tuple(owners):comm['all_proposals_assessment']}
        for o in owners:values[(o,)]=nt['solo'][o]
        require(values[tuple(published)]==dict(verified=rec['verified'],utility=rec['utility']),
            'exact actual publication group judgment')
        for o in owners:
            base=tuple(p for p in published if p!=o);inc=tuple(sorted((*base,o)))
            a,b=values[inc],values[base]
            credit=targets(a,{o:b},nt['empty'],{o:nt['solo'][o]})['activation'][o]
            expected=dict(included=list(inc),excluded=list(base),with_owner=a,without_owner=b,credit=credit)
            require(comm['evidence'][o]==expected,'exact publication causal credit')
        updates=comm['updates']
        require(type(updates) is list and (not updates or [u['owner'] for u in updates]==owners),
            'all-or-none independent publication update')
        for u in updates:
            o=u['owner'];x,w,rev,prior=local[o];reward=comm['evidence'][o]['credit']['target']
            before=float(w@x);fit_receipt=None
            if portable_scores:
                error=check_score(u['before'],w,x)
                require(u['before']==comm['decisions'][o]['score'],'exact recorded publication update input score')
                if error:score_differences.append(dict(episode=ep,owner=o,field='before',recorded=u['before'],recomputed=before,absolute_error=error))
                before=u['before']
            if budget.get('stratified_publication'):
                new,fit_receipt=fit(x,reward,observations.get(o,[])[:SCAN-1])
            else:new=w+LR*(reward-before)*x
            weights=new.tolist()
            require(bool(torch.isfinite(new).all()),'finite replayed local material')
            digest=pin([HEAD_CONTRACT,session,o,rev+1,ep,prior,weights])
            after=float(new@x)
            if portable_scores:
                error=check_score(u['after'],new,x)
                if error:score_differences.append(dict(episode=ep,owner=o,field='after',recorded=u['after'],recomputed=after,absolute_error=error))
                after=u['after']
            expected=dict(owner=o,revision=rev+1,sha256=digest,target=reward,before=before,after=after)
            if budget.get('stratified_publication'):expected['fit']=fit_receipt
            require(u==expected and heads.get((o,rev+1))==(ep,prior,weights,digest),
                'exact replayed publication weight transition')
            states[o]=(new,rev+1,digest);seen.add((o,rev+1));count+=1
            observations.setdefault(o,[]).insert(0,(x,reward,dict(revision=rev+1,head_sha256=digest,receipt_sha256=h)))
            observations[o]=observations[o][:SCAN-1]
        for o,(_,w,rev,prior) in local.items():
            if o not in states:states[o]=(w,rev,prior)
        native_calls+=rec['core_calls']
    require(seen==set(heads),'no unbound publication revision')
    result=dict(contract=CONTRACT,session=session,episodes=len(rows),native_calls=native_calls,updates=count,
        final_heads={k:dict(weights=w.tolist(),revision=rev,sha256=h) for k,(w,rev,h) in sorted(states.items())},
        original_verifier_judgments_reused=True,native_regeneration=False,semantic_truth_proven=False,
        release_authorized=False)
    if portable_scores:
        result.update(contract=PORTABLE,score_differences=score_differences,exact_score_replay=not score_differences,
            exact_feature_and_weight_replay=True,decision_signs_preserved=True)
    return result
