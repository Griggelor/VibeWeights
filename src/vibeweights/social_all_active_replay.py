"""Exact material replay for the bounded all-active, guarded text experiments.

Rebuild activation/invitation weights in an isolated chronological in-memory
journal, reusing the original local fit operators on *only* preceding verified
rows. Combine with existing reception/publication and semantic auditors.
No native generation, no selection replay beyond the explicit all-active
contract, no changes to the input database.
"""
import json
import sqlite3
import torch
from .dialogue_learning import require
from .qwen3_fragments import _hash
from .social_native_text import POLICY
from .social_native_maturation import targets
from .social_native_text import normalize_budget
from .social_serial import credit
from .social_revisions import history
from .social_head_replay import POLICY as RIDGE,STRATIFIED_POLICY,fit,fit_stratified
from .social_joint_head_replay import audit as joint_audit
from .social_reception_replay import audit as independent_audit,check_score
from .social_semantic_replay import audit_episode as independent_semantic

CONTRACT='native-all-active-social-four-head-replay-v1'

def audit(db,session,*,membership_requests=None,forced_held_control=False,portable_scores=False):
    require(type(portable_scores) is bool and (not portable_scores or membership_requests is None),
        'separate scalar-only profile for fixed all-active membership')
    differences=[]
    def scalar(recorded,w,x,ep,o,peer,field):
        actual=float(w@x)
        if not portable_scores:return actual
        error=check_score(recorded,w,x)
        if field=='decision':require((recorded>=0.)==(actual>=0.),'portable activation sign changed')
        if error:differences.append(dict(episode=ep,owner=o,peer=peer,field=field,recorded=recorded,recomputed=actual,absolute_error=error))
        return recorded
    require(type(forced_held_control) is bool and (not forced_held_control or membership_requests is not None),
        'explicit matched held control requires request schedule')
    chain=history(db,session)
    require(len(chain)==1,'fixed neutral-start population required')
    spec,popsha=chain[0];owners=sorted(spec['cores']);width=spec['width']
    policy=spec.get('head_policy','online-sgd-v1')
    require(spec['credit_policy']==POLICY and len(owners)==2
        and policy in ('online-sgd-v1',RIDGE,STRATIFIED_POLICY),'bounded all-active native social population')
    episodes=db.execute('SELECT episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1 WHERE session=? ORDER BY rowid',(session,)).fetchall()
    require(bool(episodes),'nonempty native social history')
    voluntary=membership_requests is not None
    if voluntary:
        require(type(membership_requests) is dict and set(membership_requests)=={e[0] for e in episodes},
            'complete explicit voluntary request schedule')
        from .social_membership_replay import replay as membership_replay
    membership=[]
    stored=db.execute('SELECT owner,peer,revision,episode,previous,weights,sha FROM social_heads_v1 WHERE session=?',(session,)).fetchall()
    heads={(o,p,rev):(ep,previous,json.loads(raw),h) for o,p,rev,ep,previous,raw,h in stored}
    require(len(heads)==len(stored),'unique social head revisions')
    memory=sqlite3.connect(':memory:')
    try:
        memory.executescript("""
        CREATE TABLE social_heads_v1(session TEXT,owner TEXT,peer TEXT,revision INTEGER,episode TEXT,previous TEXT,weights TEXT,sha TEXT,PRIMARY KEY(session,owner,peer,revision));
        CREATE TABLE social_episodes_v1(session TEXT,episode TEXT,spec_sha TEXT,receipt TEXT,receipt_sha TEXT,PRIMARY KEY(session,episode));
        """)
        states={(o,p):(torch.zeros(width,dtype=torch.float32),0,'') for o in owners for p in ('',*(k for k in owners if k!=o))}
        seen=set();counts={'activation':0,'invitation':0};joint=None;frozen=False
        for ep,sh,raw,h in episodes:
            rec=json.loads(raw);nt=rec['native_text'];b=normalize_budget(nt['budget'])
            require(_hash(rec)==h and rec['session']==session and rec['episode']==ep
                and rec['spec_sha256']==sh,'exact native social episode receipt')
            is_joint=bool(b.get('joint_social'))
            if joint is None:joint=is_joint
            require(is_joint==joint and b.get('semantic_feedback')==b.get('causal_social_credit')==1
                and b.get('resolved_public_semantic_learning' if joint else 'resolved_semantic_learning')==1,
                'fixed guarded native social mode')
            if not joint:independent_semantic(rec)
            guard=nt['public_learning_resolution' if joint else 'learning_resolution']
            requested=guard['requested_learning'];effective=guard['effective_learning']
            require(type(requested) is bool and type(effective) is bool and not (frozen and requested),'chronological frozen held phase')
            if not requested:frozen=True
            if voluntary:
                require(is_joint,'voluntary replay currently requires guarded joint mode')
                m=membership_requests[ep]
                require(type(m) is dict and set(m)=={'shots','seed'} and type(m['shots']) is int
                    and 0<=m['shots']<=2 and type(m['seed']) is int and 0<=m['seed']<2**63
                    and (requested or m['shots']==0) and (requested or not b.get('publication_shot')),
                    'bounded practice-only voluntary shots')
            else:
                require(rec['members']==rec['self_activated']==owners and not rec['shot_ids']
                    and set(rec['scores'])==set(owners),'exact all-active members')
                m={'shots':0,'seed':0}
            # Bind the original request rather than inferring membership policy.
            request=dict(population=spec,impulse=rec['impulse'],payload=rec['payload'],oracle=rec['oracle_id'],
                shots=m['shots'],seed=m['seed'],learn=requested,recall=True,all_active=not voluntary or (forced_held_control and not requested),member_budget=32,invite_budget=128,text_budget=b)
            require(_hash(request)==sh,'exact explicit native social episode request' if voluntary else 'exact default all-active episode request')
            x=torch.tensor(rec['impulse'],dtype=torch.float32)
            require(x.shape==(width,) and bool(torch.isfinite(x).all()) and 0<float(x.norm())<=1.000001,
                'exact bounded social impulse')
            require(rec['scores']=={o:scalar(rec['scores'][o],states[o,''][0],x,ep,o,'','decision') for o in owners},'exact pre-feedback activation scores')
            if voluntary:membership.append(dict(episode=ep,**membership_replay(rec,owners,states,x,m,all_active=forced_held_control and not requested)))
            public=nt['communication']['published'] if joint else owners
            full=dict(verified=rec['verified'],utility=rec['utility'])
            marginal,participation,individual=credit(full,rec['without'],nt['empty'],nt['solo'])
            require(rec['marginal']==marginal and nt['participation']==participation and nt['independent']==individual,
                'exact group causal credit')
            maturation=targets(full,rec['without'],nt['empty'],nt['solo'])
            require(maturation==nt['social_maturation'] and sorted(maturation['activation'])==public,
                'exact native activation and invitation targets')
            wanted=[]
            if effective:
                wanted.extend((o,'',maturation['activation'][o]['target'],.15) for o in public)
                wanted.extend((o,p,maturation['invitations'][o][p],.2) for o in public for p in public
                    if p!=o and p in maturation['invitations'][o])
            require([(u['owner'],u['peer'],u['reward']) for u in rec['updates']]==[(o,p,y) for o,p,y,_ in wanted],
                'exact social update coverage and targets')
            for (o,p,y,lr),u in zip(wanted,rec['updates'],strict=True):
                w,rev,prior=states[o,p];before=scalar(u['before'],w,x,ep,o,p,'before');replay=None
                if policy==RIDGE:new,replay=fit(memory,session,o,p,rev,x,y)
                elif policy==STRATIFIED_POLICY:new,replay=fit_stratified(memory,session,o,p,rev,x,y)
                else:new=w+lr*(y-before)*x
                require(bool(torch.isfinite(new).all()),'finite reconstructed social material')
                weights=new.tolist();digest=_hash([session,o,p,rev+1,ep,prior,weights])
                expected=dict(owner=o,peer=p,revision=rev+1,sha256=digest,reward=y,before=before,after=scalar(u['after'],new,x,ep,o,p,'after'))
                if replay is not None:expected['local_replay']=replay
                if portable_scores:
                    require(heads.get((o,p,rev+1))==(ep,prior,weights,digest),'portable scalar profile requires exact activation/invitation weights and ancestry')
                require(u==expected and heads.get((o,p,rev+1))==(ep,prior,weights,digest),
                    'exact replayed activation/invitation weight transition')
                memory.execute('INSERT INTO social_heads_v1 VALUES(?,?,?,?,?,?,?,?)',
                    (session,o,p,rev+1,ep,prior,json.dumps(weights,separators=(',',':')),digest))
                states[o,p]=(new,rev+1,digest);seen.add((o,p,rev+1));counts['invitation' if p else 'activation']+=1
            memory.execute('INSERT INTO social_episodes_v1 VALUES(?,?,?,?,?)',(session,ep,sh,raw,h))
        require(seen==set(heads),'no unbound activation/invitation revision')
        local=joint_audit(db,session,portable_scores=portable_scores) if joint else independent_audit(db,session,portable_scores=portable_scores)
        def row(v):
            w,rev,h=v;return dict(weights=w.tolist(),revision=rev,sha256=h)
        finals={kind:{o:row(states[o,next(k for k in owners if k!=o) if kind=='invitation' else '']) for o in owners}
            for kind in ('activation','invitation')}
        if joint:finals.update(local['final_heads']);counts.update(local['updates'])
        else:
            finals['reception']=local['final_heads'];counts['reception']=local['updates'];counts['publication']=0
            require(not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='social_communication_heads_v1'").fetchone()
                or not db.execute('SELECT 1 FROM social_communication_heads_v1 WHERE session=? LIMIT 1',(session,)).fetchone(),
                'no independent publication material')
        result=dict(contract=CONTRACT,session=session,population_sha256=popsha,head_policy=policy,
            episodes=len(episodes),native_calls=local['native_calls'],updates=counts,final_heads=finals,
            joint=joint,strict_exact_material=True,all_active_request_bound=True,learned_membership_tested=False,
            native_regeneration=False,semantic_truth_proven=False,admission=False)
        if portable_scores:
            result.update(contract='native-all-active-four-head-portable-scalar-diagnostic-v1',
                exact_score_replay=not differences and local['exact_score_replay'],
                activation_invitation_score_differences=differences,
                publication_reception_score_differences=local['score_differences'],historical_strict_gate_changed=False)
        if voluntary:result.update(contract='native-matched-forced-held-control-four-head-replay-v1' if forced_held_control else 'native-voluntary-social-four-head-replay-v1',
            all_active_request_bound=False,voluntary_request_bound=True,membership_chronology=membership,
            voluntary_membership_replayed=True)
        if forced_held_control:
            require(frozen,'matched control requires frozen held episodes')
            result['forced_held_control']=True
        return result
    finally:memory.close()
