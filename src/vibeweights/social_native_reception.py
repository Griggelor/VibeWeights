"""Bounded owner-local reception in the existing native exchange.

Two real reconsiderations per receiver: own proposal alone vs own plus the
actual peer proposal. All calls and local choices precede independent feedback.
No peer ranking, answer insertion, production release, or semantic claim.
"""
import json, math
import torch
from .dialogue_learning import require,pin
from .qwen3_fragments import _hash
from .social_native_text import validate_reply
from .social_native_communication import feature

CONTRACT='native-local-reception-v1'
LR=.35

def install(db):
    db.execute("""CREATE TABLE IF NOT EXISTS social_reception_heads_v1(
        session TEXT NOT NULL, owner TEXT NOT NULL, revision INTEGER NOT NULL,
        episode TEXT NOT NULL, previous TEXT NOT NULL, weights TEXT NOT NULL,
        sha TEXT NOT NULL, PRIMARY KEY(session,owner,revision))""")

def features(impulse,own,peer):
    # Lexical reference baseline, not a learned semantic representation.
    # No owner identity, expected answer, reward, or verifier in the input.
    x=torch.cat((feature(impulse,own),feature(impulse,peer)))
    return (x/x.norm()).float()

def head(db,session,owner,width,*,upto=None):
    install(db)
    from .social_reception_lineage import read_seed
    w,prior=read_seed(db,session,owner,width)
    rows=db.execute('SELECT revision,episode,previous,weights,sha FROM social_reception_heads_v1 WHERE session=? AND owner=? AND (? IS NULL OR revision<=?) ORDER BY revision',(session,owner,upto,upto)).fetchall()
    require(upto is None or len(rows)==upto,'reception historical revision missing')
    for i,(rev,episode,previous,raw,sha) in enumerate(rows,1):
        try:v=json.loads(raw)
        except (ValueError,TypeError):require(False,'reception head integrity')
        require(rev==i and previous==prior and type(v) is list and len(v)==width
                and all(type(a) in (int,float) and math.isfinite(a) for a in v)
                and sha==pin([CONTRACT,session,owner,rev,episode,previous,v]),'reception head integrity')
        old=db.execute('SELECT receipt,receipt_sha FROM social_episodes_v1 WHERE session=? AND episode=?',(session,episode)).fetchone()
        require(old is not None,'reception head committed episode')
        receipt=json.loads(old[0])
        require(_hash(receipt)==old[1] and any(u['owner']==owner and u['revision']==rev and u['sha256']==sha
                for u in receipt.get('native_text',{}).get('reception',{}).get('updates',[])),
                'reception head receipt binding')
        w=torch.tensor(v,dtype=torch.float32)
        require(bool(torch.isfinite(w).all()),'reception head integrity')
        prior=sha
    return w,len(rows),prior

def refine(pop,session,impulse,question,group,groups,initial,limit):
    require(len(group)<=2,'bounded reception membership')
    usage=dict(native_calls=len(initial),output_tokens=sum(len(v['tokens']) for v in initial.values()),
               prefix_tokens=sum(v['prefix_tokens'] for v in initial.values()))
    responses={g:{k:initial[k] for k in g} for g in groups}
    local={};decisions={};variants={}
    if len(group)==2:
        for owner in group:
            peer=next(k for k in group if k!=owner)
            x=features(impulse,initial[owner],initial[peer])
            w,rev,prior=head(pop.db,session,owner,len(x))
            score=float(w@x)
            decisions[owner]=dict(peer=peer,receive=score>=0.,score=score,revision=rev,head_sha256=prior,
                feature_sha256=pin(x.tolist()),own_sha256=pin(initial[owner]),peer_sha256=pin(initial[peer]))
            local[owner]=(x,w,rev,prior)
        for owner in group:
            peer=decisions[owner]['peer'];core=pop.cores[owner]
            own=(initial[owner]['text'],initial[owner]['terminated'])
            other=(initial[peer]['text'],initial[peer]['terminated'])
            variants[owner]={}
            for name,peers in [('without',()),('with',(other,))]:
                core.assert_live()
                result=validate_reply(core.refine_text(question,own,peers,limit),limit)
                core.assert_live()
                variants[owner][name]=result
                usage['native_calls']+=1
                usage['output_tokens']+=len(result['tokens']);usage['prefix_tokens']+=result['prefix_tokens']
        responses[tuple(group)]={k:variants[k]['with' if decisions[k]['receive'] else 'without'] for k in group}
    exchange=dict(contract=CONTRACT,initial=initial,decisions=decisions,variants=variants,
        all_generations_before_verification=True,local_consent_learned=True,central_synthesis=False,
        actual_recomputed_removals=True)
    return responses,exchange,usage,(local,decisions,variants)

def target(included,excluded):
    # A verified repair or deterioration, with matching utility direction.
    # Unverified positivity, majority and merely redundant results are neutral.
    delta=included['utility']-excluded['utility']
    if included['verified'] and not excluded['verified'] and delta>0:return min(1.,delta),'verified_reception_repairs'
    if excluded['verified'] and not included['verified'] and delta<0:return max(-1.,delta),'verified_reception_harms'
    return None,'unresolved_or_redundant'

INDIVIDUAL_CONTRACT='native-individual-reception-credit-v1'

def combined_target(group,individual):
    """Group repair/harm has priority. Individual evidence is separately
    qualified and may teach only when observed group assessment is unchanged."""
    g,reason=target(group['with'],group['without'])
    i,individual_reason=target(individual['with'],individual['without'])
    if g is not None:
        chosen=g;why=reason
    elif group['with']==group['without'] and i is not None:
        chosen=i;why='verified_individual_repair' if i>0 else 'verified_individual_harm'
    else:
        chosen=None;why='unresolved_or_redundant'
    return dict(target=chosen,reason=why,group_target=g,group_reason=reason,
        individual_target=i,individual_reason=individual_reason,
        group_assessment_unchanged=group['with']==group['without'])

def learn(db,session,episode,state,actual,evaluate,*,enabled,individual_credit=False):
    local,decisions,variants=state
    evidence={};updates=[];calls=0
    # Hold the other receiver's actual response fixed; evaluate two already
    # generated alternatives. This is a one-round conditional intervention,
    # not a replay of a multi-round causal cascade.
    for owner in sorted(decisions):
        pair={}
        for arm in ('with','without'):
            pair[arm]=evaluate({**actual,owner:variants[owner][arm]});calls+=1
        reward,reason=target(pair['with'],pair['without'])
        evidence[owner]=dict(assessments=pair,target=reward,reason=reason,
            fixed_other_response_sha256=pin({k:v for k,v in actual.items() if k!=owner}))
        if individual_credit:
            single={}
            for arm in ('with','without'):
                single[arm]=evaluate({owner:variants[owner][arm]});calls+=1
            evidence[owner].update(combined_target(pair,single),individual_assessments=single)
    if enabled:
        for owner,row in evidence.items():
            reward=row['target']
            if reward is None:continue
            x,w,rev,prior=local[owner]
            before=float(w@x);w=w+LR*(reward-before)*x
            require(bool(torch.isfinite(w).all()),'finite reception update')
            v=w.tolist();sha=pin([CONTRACT,session,owner,rev+1,episode,prior,v])
            db.execute('INSERT INTO social_reception_heads_v1 VALUES(?,?,?,?,?,?,?)',
                (session,owner,rev+1,episode,prior,json.dumps(v,separators=(',',':')),sha))
            updates.append(dict(owner=owner,revision=rev+1,sha256=sha,target=reward,before=before,after=float(w@x)))
    receipt=dict(contract=CONTRACT,decisions=decisions,evidence=evidence,updates=updates,
        actual_native_interventions=True,all_decisions_before_oracle=True,central_assignment=False,
        semantic_generalization_proven=False,release_authorized=False)
    if individual_credit:
        receipt['credit_contract']=INDIVIDUAL_CONTRACT
    return receipt,calls
