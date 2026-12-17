"""Independent owner-local communication after private proposal generation.

All decisions precede oracle feedback. Withheld private proposals are used
only in bounded diagnostic counterfactuals, never as published contributions.
This optional reference path is not a production release mechanism.
"""
import hashlib,json,math,re
import torch
from .dialogue_learning import require,pin
from .qwen3_fragments import _hash
from .social_native_maturation import targets
CONTRACT='native-local-communication-v1'
WIDTH=64
LR=.35

def install(db):
    db.execute('''CREATE TABLE IF NOT EXISTS social_communication_heads_v1(
        session TEXT NOT NULL, owner TEXT NOT NULL, revision INTEGER NOT NULL,
        episode TEXT NOT NULL, previous TEXT NOT NULL, weights TEXT NOT NULL,
        sha TEXT NOT NULL, PRIMARY KEY(session,owner,revision))''')

def feature(question_impulse,proposal):
    # Fixed local text-only sketch plus the already received impulse.
    # No peer text, target, owner label, or oracle features.
    z=torch.zeros(WIDTH,dtype=torch.float64)
    words=re.findall(r'\w+',proposal['text'].casefold())
    for i,w in enumerate(words):
        for kind,value in [('w',w),*([('b',words[i-1]+' '+w)] if i else [])]:
            h=hashlib.sha256(('native-communication-v1:'+kind+':'+value).encode()).digest()
            z[int.from_bytes(h[:4],'big')%WIDTH]+=1 if h[4]&1 else -1
    if float(z.norm())>0:z/=z.norm()
    # Termination is observable by the owner, not a semantic oracle.
    x=torch.cat([torch.tensor(question_impulse,dtype=torch.float64),z,torch.tensor([1.,float(proposal['terminated'])],dtype=torch.float64)])
    return (x/x.norm()).float()

def head(db,session,owner,width):
    row=db.execute('SELECT revision,episode,previous,weights,sha FROM social_communication_heads_v1 WHERE session=? AND owner=? ORDER BY revision DESC LIMIT 1',(session,owner)).fetchone()
    if row is None:return torch.zeros(width,dtype=torch.float32),0,''
    rev,episode,previous,raw,sha=row
    w=json.loads(raw)
    require(type(w) is list and len(w)==width and all(type(v) in (float,int) and math.isfinite(v) for v in w)
            and sha==pin([CONTRACT,session,owner,rev,episode,previous,w]),'communication head integrity')
    prior=db.execute('SELECT sha FROM social_communication_heads_v1 WHERE session=? AND owner=? AND revision=?',(session,owner,rev-1)).fetchone()
    require((rev==1 and not previous and prior is None) or (rev>1 and prior==(previous,)),'communication head ancestry')
    old=db.execute('SELECT receipt,receipt_sha FROM social_episodes_v1 WHERE session=? AND episode=?',(session,episode)).fetchone()
    require(old is not None,'communication update requires committed episode')
    receipt=json.loads(old[0])
    require(_hash(receipt)==old[1] and any(u['owner']==owner and u['revision']==rev and u['sha256']==sha
            for u in receipt['native_text']['communication']['updates']),'communication head receipt binding')
    return torch.tensor(w,dtype=torch.float32),rev,sha

def decide(db,session,impulse,proposals,*,canonical=False):
    install(db)
    from .social_canonical_publication import profile,exact_score
    profile(db,session,canonical,create=True)
    decisions={};local={}
    for owner,v in sorted(proposals.items()):
        x=feature(impulse,v);w,rev,sha=head(db,session,owner,len(x))
        score=exact_score(w,x) if canonical else float(w@x)
        decisions[owner]=dict(score=score,publish=score>=0.,revision=rev,head_sha256=sha,feature_sha256=pin(x.tolist()),
                             proposal_sha256=pin(v))
        local[owner]=(x,w,rev,sha)
    return decisions,local

def learn(db,session,episode,local,decisions,assessment,empty,solo,*,enabled,stratified=False):
    published=tuple(k for k in sorted(decisions) if decisions[k]['publish'])
    full=assessment(published);evidence={};updates=[]
    # Freeze all actual and counterfactual assessments before any head update.
    for owner in sorted(decisions):
        base=tuple(k for k in published if k!=owner)
        included=tuple(sorted((*base,owner)))
        a,b=assessment(included),assessment(base)
        v=targets(a,{owner:b},empty,{owner:solo[owner]})['activation'][owner]
        evidence[owner]=dict(included=list(included),excluded=list(base),with_owner=a,without_owner=b,credit=v)
    updates=commit_updates(db,session,episode,local,
        {owner:v['credit']['target'] for owner,v in evidence.items()},enabled=enabled,stratified=stratified)
    return full,dict(contract=CONTRACT,published=list(published),withheld=sorted(set(decisions)-set(published)),
        decisions=decisions,evidence=evidence,updates=updates,all_decisions_before_oracle=True,
        counterfactual_private_proposals_not_published=True,central_assignment=False,release_authorized=False)

def commit_updates(db,session,episode,local,rewards,*,enabled,stratified=False,joint_stratified=False,canonical=False):
    """Same local material update for independent and public-exchange modes."""
    require(sum(bool(v) for v in (stratified,joint_stratified,canonical))<=1,'separate stratified publication profiles')
    from .social_canonical_publication import profile,exact_score
    profile(db,session,canonical)
    stratified=bool(stratified or joint_stratified)
    updates=[]
    if enabled:
        for owner,reward in sorted(rewards.items()):
            if reward is None:continue
            require(type(reward) in (float,int) and math.isfinite(reward) and -1<=reward<=1,
                    'bounded local communication target')
            x,w,rev,prior=local[owner];before=exact_score(w,x) if canonical else float(w@x)
            fit_receipt=None
            if canonical:
                from .social_canonical_publication import fit
                from .social_publication_stratified import history
                w,fit_receipt=fit(x,reward,history(db,session,owner,rev,len(x),joint=True,canonical=True))
            elif stratified:
                from .social_publication_stratified import fit,history
                w,fit_receipt=fit(x,reward,history(db,session,owner,rev,len(x),joint=joint_stratified))
            else:w=w+LR*(reward-before)*x
            require(bool(torch.isfinite(w).all()),'finite local communication update')
            weights=w.tolist();sha=pin([CONTRACT,session,owner,rev+1,episode,prior,weights])
            db.execute('INSERT INTO social_communication_heads_v1 VALUES(?,?,?,?,?,?,?)',
                (session,owner,rev+1,episode,prior,json.dumps(weights,separators=(',',':')),sha))
            row=dict(owner=owner,revision=rev+1,sha256=sha,target=reward,before=before,after=exact_score(w,x) if canonical else float(w@x))
            if stratified or canonical:row['fit']=fit_receipt
            updates.append(row)
    return updates
