"""A shot can activate a learned, recursively recruited coalition."""
import random
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation,AffineSocialCore


def cores():
    return [AffineSocialCore(k,[[0.],[0.],[0.]],[.25*float(i==j) for j in range(3)])
            for i,k in enumerate(('a','b','c'))]


def run(pop,ep,target,**kw):
    def oracle(v):return v==target,max(-1.,1.-sum(abs(a-b) for a,b in zip(v,target)))
    return pop.run('s',ep,[1.],[1.],oracle,oracle_id='test',**kw)


def seed_for(pair,n):
    return next(i for i in range(1000) if set(random.Random(i).sample(['a','b','c'],n))==set(pair))


def test_shot_recursive_chain_and_shared_budgets(tmp_path):
    path=tmp_path/'shots.sqlite';db=Cooperation(path)
    try:
        p=SocialPopulation(db,cores(),width=1,credit_policy='isolated-activation-v2')
        # Actual verified pair experiences only: a--b and b--c, never a--c.
        for pair,target in [('ab',(.25,.25,0.)),('bc',(0.,.25,.25))]:
            for i in range(16):
                r=run(p,f'{pair}-{i}',target,shots=2,seed=seed_for(pair,2),recall=False)
                assert r['verified'] and set(r['members'])==set(pair)
        assert not db.db.execute("SELECT 1 FROM social_heads_v1 WHERE owner='a' AND peer='c'").fetchone()
    finally:db.close()
    db=Cooperation(path)
    try:
        p=SocialPopulation(db,cores(),width=1,credit_policy='isolated-activation-v2')
        target=(.25,.25,.25);seed=seed_for('a',1)
        old=run(p,'legacy',target,shots=1,seed=seed,learn=False)
        assert old['self_activated']==[] and old['members']==['a'] and not old['verified']
        good=run(p,'new',target,shots=1,seed=seed,learn=False,shot_recall=True)
        assert good['verified'] and good['self_activated']==[] and good['shot_ids']==['a']
        assert good['shot_recall']['recruited']==['b','c'] and good['core_calls']==3
        assert [(e['owner'],e['peer']) for e in good['events'] if e['kind']=='INVITE']==[('a','b'),('b','c')]
        assert run(p,'new',target,shots=1,seed=seed,learn=False,shot_recall=True)=={**good,'historical':True}
        with pytest.raises(ContractError,match='episode identity'):
            run(p,'new',target,shots=1,seed=seed,learn=False)
        for ep,options in [('no-recall',{'recall':False}),('no-budget',{'invite_budget':0}),
                           ('one-invite',{'invite_budget':1}),('two-members',{'member_budget':2})]:
            r=run(p,ep,target,shots=1,seed=seed,learn=False,shot_recall=True,**options)
            assert not r['verified'] and r['core_calls']<=options.get('member_budget',2)
            assert r['shot_recall']['invitation_attempts']<=options.get('invite_budget',2)
        assert run(p,'two-members-replay',target,shots=1,seed=seed,learn=False,shot_recall=True,
                   member_budget=2)['events'][-1]['kind']=='PROBE'
    finally:db.close()


def test_exploratory_recruits_are_not_regular_conflict_claimants():
    db=Cooperation()
    try:
        # a supports port0; b and c both claim port1, c incorrectly.
        cs=[AffineSocialCore('a',[[0.],[0.]],[1.,0.]),
            AffineSocialCore('b',[[0.],[0.]],[0.,.25]),
            AffineSocialCore('c',[[0.],[0.]],[0.,.75])]
        p=SocialPopulation(db,cs,width=1,credit_policy='isolated-activation-v2')
        def ep(id,target,**kw):
            return p.run('s',id,[1.],[1.],lambda v:(v==target,max(-1.,1.-sum(abs(a-b) for a,b in zip(v,target))/2)),
                oracle_id='test',**kw)
        # Verify a+b and learn mutual invitations in an independent session context.
        for i in range(16):
            ep(f'base-{i}',(1.,.25),shots=2,seed=seed_for('ab',2),recall=False)
        # c has no verified history; no fabricated invitations are possible.
        r=ep('probe',(1.,.25),shots=1,seed=seed_for('c',1),shot_recall=True,
             proposal_policy='exact-alternatives-v1',learn=False)
        assert r['verified'] and r['shot_recall']['recruited']==[]
        assert r['shot_recall']['exploratory_members']==['c']
        assert r['proposal_coordination']['withdrawn_shots']==['c']
    finally:db.close()
