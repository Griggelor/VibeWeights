"""Read-only, neutral-start joint public communication/reception material replay.

The archived structured judgments are checked by the separate episode auditor.
Exact feature, revision, ancestry and weight transitions are required. The
optional scalar profile uses the existing bounded FP32 score check, never a
weight tolerance. Activation/invitation heads are not reconstructed here.
"""
import json
import torch
from .dialogue_learning import pin,require
from .qwen3_fragments import _hash
from .social_native_communication import CONTRACT as PUB,feature,LR as PUB_LR
from .social_native_reception import CONTRACT as REC,features,LR as REC_LR
from .social_native_joint import publication_shot
from .social_joint_semantic_replay import audit_episode
from .social_reception_replay import check_score

CONTRACT='native-joint-public-head-replay-v1'
PORTABLE='native-joint-public-portable-score-replay-v1'

def audit(db,session,*,portable_scores=False):
    require(type(portable_scores) is bool,'explicit portable score policy')
    rows=db.execute('SELECT episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1 WHERE session=? ORDER BY rowid',(session,)).fetchall()
    require(bool(rows),'nonempty joint public history')
    tables={x[0] for x in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    for name in ('social_reception_seeds_v1','social_reception_seed_anchors_v1'):
        if name in tables:
            require(not db.execute('SELECT 1 FROM '+name+' WHERE session=? LIMIT 1',(session,)).fetchone(),'neutral-start joint replay only')
    kinds={'publication':('social_communication_heads_v1',PUB,PUB_LR),
           'reception':('social_reception_heads_v1',REC,REC_LR)}
    heads={};states={};seen={};counts={};differences=[]
    for kind,(table,_,_) in kinds.items():
        raw=db.execute('SELECT owner,revision,episode,previous,weights,sha FROM '+table+' WHERE session=?',(session,)).fetchall()
        heads[kind]={(o,rev):(ep,previous,json.loads(w),h) for o,rev,ep,previous,w,h in raw}
        require(len(heads[kind])==len(raw),'unique stored joint revisions')
        states[kind]={};seen[kind]=set();counts[kind]=0
    calls=0;stratified_profile=None;canonical_profile=None
    def scalar(kind,ep,o,field,recorded,w,x):
        if kind=='publication' and canonical_profile:
            from .social_canonical_publication import exact_score
            return exact_score(w,x)
        actual=float(w@x)
        if not portable_scores:return actual
        error=check_score(recorded,w,x)
        if field=='decision':require((recorded>=0.)==(actual>=0.),'portable joint decision sign changed')
        if error:differences.append(dict(kind=kind,episode=ep,owner=o,field=field,recorded=recorded,recomputed=actual,absolute_error=error))
        return recorded
    for ep,spec,raw,h in rows:
        rec=json.loads(raw)
        require(_hash(rec)==h and rec['session']==session and rec['episode']==ep and rec['spec_sha256']==spec,'exact joint episode')
        nt=rec['native_text'];b=nt['budget'];ex=nt['exchange']
        require(b.get('resolved_public_semantic_learning')==1,'explicit joint public learning receipt required')
        audit_episode(rec)
        stratified=bool(b.get('joint_stratified_publication'))
        if stratified_profile is None:stratified_profile=stratified
        require(stratified_profile==stratified,'fixed joint publication learning profile')
        canonical=bool(b.get('joint_canonical_publication'))
        if canonical_profile is None:canonical_profile=canonical
        require(canonical_profile==canonical and not (canonical and stratified),'fixed canonical publication learning profile')
        from .social_canonical_publication import profile
        profile(db,session,canonical)
        res=nt['public_learning_resolution'];requested=res['requested_learning'];effective=res['effective_learning']
        require(type(requested) is bool and type(effective) is bool,'explicit joint learning flags')
        comm=nt['communication'];rr=nt['reception'];public=comm['published']
        proposals={**ex['initial'],**ex['private_initial']}
        parts={'publication':comm,'reception':rr}
        for kind,part in parts.items():
            _,contract,lr=kinds[kind];local={}
            for o,d in sorted(part['decisions'].items()):
                if kind=='publication':
                    x=feature(rec['impulse'],proposals[o])
                else:
                    peer=next(p for p in public if p!=o)
                    x=features(rec['impulse'],proposals[o],proposals[peer])
                w,rev,prior=states[kind].get(o,(torch.zeros_like(x),0,''))
                require(w.shape==x.shape,'same joint owner feature ABI')
                score=scalar(kind,ep,o,'decision',d['score'],w,x)
                expected=dict(score=score,revision=rev,head_sha256=prior,feature_sha256=pin(x.tolist()))
                if kind=='publication':
                    shot=bool(requested and b.get('publication_shot') and publication_shot(session,ep,o))
                    control=bool(b.get('consented_publication_control'))
                    if control:expected['consented_publication_control']=True
                    expected.update(proposal_sha256=pin(proposals[o]),publication_shot=shot,publish=score>=0. or shot or control)
                else:expected.update(peer=peer,receive=score>=0.,own_sha256=pin(proposals[o]),peer_sha256=pin(proposals[peer]))
                require(d==expected,'exact replayed joint '+kind+' decision')
                local[o]=(x,w,rev,prior)
            eligible=[o for o in sorted(part['evidence']) if part['evidence'][o]['target'] is not None] if effective else []
            require([u['owner'] for u in part['updates']]==eligible,'exact effective joint '+kind+' update coverage')
            for u in part['updates']:
                o=u['owner'];x,w,rev,prior=local[o];reward=part['evidence'][o]['target']
                before=scalar(kind,ep,o,'before',u['before'],w,x)
                require(before==part['decisions'][o]['score'],'exact joint update input score')
                fit_receipt=None
                if kind=='publication' and canonical:
                    from .social_canonical_publication import fit
                    from .social_publication_stratified import history
                    new,fit_receipt=fit(x,reward,history(db,session,o,rev,len(x),joint=True,canonical=True))
                elif kind=='publication' and stratified:
                    from .social_publication_stratified import fit,history
                    new,fit_receipt=fit(x,reward,history(db,session,o,rev,len(x),joint=True))
                else:new=w+lr*(reward-before)*x
                require(bool(torch.isfinite(new).all()),'finite joint material')
                weights=new.tolist();digest=pin([contract,session,o,rev+1,ep,prior,weights])
                after=scalar(kind,ep,o,'after',u['after'],new,x)
                expected=dict(owner=o,revision=rev+1,sha256=digest,target=reward,before=before,after=after)
                if fit_receipt is not None:expected['fit']=fit_receipt
                require(u==expected and heads[kind].get((o,rev+1))==(ep,prior,weights,digest),
                    'exact replayed joint '+kind+' weight transition')
                states[kind][o]=(new,rev+1,digest);seen[kind].add((o,rev+1));counts[kind]+=1
            for o,(_,w,rev,prior) in local.items():
                if o not in states[kind]:states[kind][o]=(w,rev,prior)
        calls+=rec['core_calls']
    require(all(seen[k]==set(heads[k]) for k in kinds),'no unbound joint revision')
    result=dict(contract=PORTABLE if portable_scores else CONTRACT,session=session,episodes=len(rows),
        native_calls=calls,updates=counts,final_heads={kind:{o:dict(weights=w.tolist(),revision=rev,sha256=h)
            for o,(w,rev,h) in sorted(state.items())} for kind,state in states.items()},
        exact_feature_and_weight_replay=True,decision_signs_preserved=True,
        activation_invitation_replayed=False,original_verifier_judgments_reused=True,native_regeneration=False,
        semantic_truth_proven=False,release_authorized=False)
    if portable_scores:result.update(score_differences=differences,exact_score_replay=not differences)
    return result
