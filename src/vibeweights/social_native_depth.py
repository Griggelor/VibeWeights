"""Local adaptive continuation over the existing public native exchange.

Experimental text bridge: no token-free latent reasoning claim. The actual
trajectory follows frozen local heads; a stopped owner's one-step shadow
is private diagnostic evidence, never sent to another core. Group removal
replays the same local stop policy with the removed owner's context absent.
Only depth heads learn here; other social heads are frozen for isolation.
"""
import json,math
import torch
from .dialogue_learning import pin,require
from .qwen3_fragments import _hash
from .social_native_text import validate_reply
from .social_native_communication import feature
from .social_native_reception import head as reception_head,features as reception_features,target

CONTRACT='native-adaptive-local-depth-v1'
LR=.35

def install(db):
    db.execute("""CREATE TABLE IF NOT EXISTS social_depth_heads_v1(
        session TEXT NOT NULL, owner TEXT NOT NULL, revision INTEGER NOT NULL,
        episode TEXT NOT NULL, previous TEXT NOT NULL, weights TEXT NOT NULL,
        sha TEXT NOT NULL, PRIMARY KEY(session,owner,revision))""")

def features(impulse,own,peer,step):
    a=feature(impulse,own)
    b=feature(impulse,peer) if peer is not None else torch.zeros_like(a)
    x=torch.cat((a,b,torch.tensor([step/2.],dtype=torch.float32)))
    return (x/x.norm()).float()

def head(db,session,owner,width):
    install(db)
    rows=db.execute('SELECT revision,episode,previous,weights,sha FROM social_depth_heads_v1 WHERE session=? AND owner=? ORDER BY revision',(session,owner)).fetchall()
    prior='';w=torch.zeros(width,dtype=torch.float32)
    for i,(rev,episode,previous,raw,sha) in enumerate(rows,1):
        try:v=json.loads(raw)
        except (ValueError,TypeError):require(False,'depth head integrity')
        require(rev==i and previous==prior and type(v) is list and len(v)==width
                and all(type(a) in (float,int) and math.isfinite(a) for a in v)
                and sha==pin([CONTRACT,session,owner,rev,episode,previous,v]),'depth head integrity')
        old=db.execute('SELECT receipt,receipt_sha FROM social_episodes_v1 WHERE session=? AND episode=?',(session,episode)).fetchone()
        require(old is not None,'depth head committed episode')
        receipt=json.loads(old[0])
        require(_hash(receipt)==old[1] and any(u['owner']==owner and u['revision']==rev and u['sha256']==sha
            for u in receipt.get('native_text',{}).get('adaptive_depth',{}).get('updates',[])),'depth head receipt binding')
        w=torch.tensor(v,dtype=torch.float32)
        require(bool(torch.isfinite(w).all()),'depth head integrity')
        prior=sha
    return w,len(rows),prior

def trajectory(pop,session,impulse,question,initial,limit,rounds,usage):
    current=dict(initial);active=set(current);trace=[];local={};applied=0;shadow=0
    reason='no_public_participant' if not active else 'round_budget'
    for step in range(1,rounds+1):
        if not active:break
        before=dict(current);decisions={};alternatives={}
        # Freeze every local choice against the same prior public snapshot.
        for owner in sorted(active):
            peer=next((k for k in sorted(before) if k!=owner),None)
            other=before[peer] if peer is not None else None
            x=features(impulse,before[owner],other,step)
            w,rev,digest=head(pop.db,session,owner,len(x))
            score=float(w@x)
            receive=False;reception_sha=''
            if other is not None:
                y=reception_features(impulse,before[owner],other)
                rw,_,reception_sha=reception_head(pop.db,session,owner,len(y))
                receive=float(rw@y)>=0.
            decisions[owner]={'continue':score>0.,'score':score,'revision':rev,'head_sha256':digest,
                'feature_sha256':pin(x.tolist()),'peer':peer,'receive':receive,'reception_head_sha256':reception_sha}
            local[(step,owner)]=(x,w,rev,digest)
        for owner,d in sorted(decisions.items()):
            core=pop.cores[owner]
            own=(before[owner]['text'],before[owner]['terminated'])
            peers=()
            if d['receive']:
                v=before[d['peer']];peers=((v['text'],v['terminated']),)
            core.assert_live()
            v=validate_reply(core.refine_text(question,own,peers,limit),limit)
            core.assert_live()
            alternatives[owner]=v
            usage['native_calls']+=1
            usage['output_tokens']+=len(v['tokens']);usage['prefix_tokens']+=v['prefix_tokens']
            if d['continue']:current[owner]=v;applied+=1
            else:active.remove(owner);shadow+=1
        trace.append(dict(step=step,before=before,decisions=decisions,alternatives=alternatives,after=dict(current)))
        if not active:reason='all_local_stop';break
        # Identical public text and termination can indicate stagnation, but
        # not truth. Do not equate exact token/prefix identity with semantic state.
        if all((current[k]['text'],current[k]['terminated'])==(before[k]['text'],before[k]['terminated']) for k in current):
            reason='text_stagnation';break
    return dict(initial=initial,rounds=trace,final=current,termination=reason,
        applied_continuations=applied,shadow_continuations=shadow),local

def run(pop,session,impulse,question,public,responses,limit,rounds,usage):
    require(len(public)<=2 and rounds in (1,2),'bounded adaptive depth')
    start=usage['native_calls'];out=dict(responses)
    key=tuple(public)
    actual,local=trajectory(pop,session,impulse,question,responses[key],limit,rounds,usage)
    out[key]=actual['final'];removals=[]
    if len(public)==2:
        for owner in public:
            g=(owner,)
            arm,_=trajectory(pop,session,impulse,question,responses[g],limit,rounds,usage)
            out[g]=arm['final'];removals.append(dict(members=list(g),trajectory=arm))
    return out,dict(actual=actual,local=local,removals=removals,additional_calls=usage['native_calls']-start)

def learn(db,session,episode,state,evaluate,*,enabled):
    evidence=[];updates=[];calls=0;by_owner={}
    for step in state['actual']['rounds']:
        for owner in sorted(step['decisions']):
            # Conditional one-step effect only; do not claim a counterfactual
            # replay of subsequent rounds from the hypothetical state.
            arms={}
            for name,v in [('continue',step['alternatives'][owner]),('stop',step['before'][owner])]:
                arms[name]=evaluate({**step['after'],owner:v});calls+=1
            reward,reason=target(arms['continue'],arms['stop'])
            evidence.append(dict(step=step['step'],owner=owner,assessments=arms,target=reward,reason=reason,
                fixed_other_response_sha256=pin({k:v for k,v in step['after'].items() if k!=owner})))
            if reward is not None:by_owner.setdefault(owner,[]).append((step['step'],reward))
    if enabled:
        for owner,rows in sorted(by_owner.items()):
            x,w,rev,prior=state['local'][(rows[0][0],owner)]
            # Batch local step gradients against one frozen pre-episode head.
            delta=torch.zeros_like(w)
            for step,reward in rows:
                y,old,r,d=state['local'][(step,owner)]
                require(r==rev and d==prior and torch.equal(old,w),'frozen depth decision material')
                delta+=(reward-float(w@y))*y
            new=w+LR*delta/len(rows)
            require(bool(torch.isfinite(new).all()),'finite depth update')
            v=new.tolist();sha=pin([CONTRACT,session,owner,rev+1,episode,prior,v])
            db.execute('INSERT INTO social_depth_heads_v1 VALUES(?,?,?,?,?,?,?)',
                (session,owner,rev+1,episode,prior,json.dumps(v,separators=(',',':')),sha))
            updates.append(dict(owner=owner,revision=rev+1,sha256=sha,targets=[dict(step=s,target=t) for s,t in rows]))
    return dict(contract=CONTRACT,actual=state['actual'],removals=state['removals'],evidence=evidence,updates=updates,
        additional_native_calls=state['additional_calls'],all_decisions_before_oracle=True,other_social_heads_frozen=True,
        local_stop_is_not_verification=True,conditional_one_step_credit=True,central_assignment=False,
        latent_reasoning_proven=False,release_authorized=False),calls
