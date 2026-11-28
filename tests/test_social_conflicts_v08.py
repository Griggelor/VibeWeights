"""Conflict negotiation learns from historical verification, not current labels."""
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation,AffineSocialCore
from vibeweights.social_conflicts import POLICY


def cores():
    return [AffineSocialCore('a',[[0.]],[1.]),AffineSocialCore('b',[[0.]],[-1.])]


def run(pop,ep,x,target=1.,**kw):
    def oracle(v):return v==(target,),max(-1.,1.-abs(v[0]-target))
    return pop.run('s',ep,[1.],[float(x)],oracle,oracle_id='test',all_active=True,
        proposal_policy=POLICY,**kw)


def test_historical_conflict_learning_distinct_and_revocation(tmp_path):
    path=tmp_path/'conflicts.sqlite';db=Cooperation(path)
    try:
        p=SocialPopulation(db,cores(),width=1,credit_policy='isolated-activation-v2')
        for i in range(5):
            r=run(p,f'repeat-{i}',1)
            assert not r['verified'] and r['released'] is None
        for i in range(3):run(p,f'frozen-{i}',i+10,learn=False)
        assert not run(p,'insufficient',20,learn=False)['verified']
        for i in (2,3):assert not run(p,f'distinct-{i}',i)['verified']
        good=run(p,'resolved',4,learn=False)
        assert good['verified'] and good['released']==[1.] and good['members']==['a']
        assert good['core_calls']==2 and good['evaluated_members']==['a','b']
        assert good['conflict_negotiation']['yielded']==['b']
        assert len(good['conflict_negotiation']['pairs'][0]['support']['a'])==3
        assert good['proposal_coordination']['conflicts']==[]
    finally:db.close()
    db=Cooperation(path)
    try:
        p=SocialPopulation(db,cores(),width=1,credit_policy='isolated-activation-v2')
        assert run(p,'resolved',4,learn=False)=={**good,'historical':True}
        wrong=run(p,'reversal',5,target=-1.)
        assert not wrong['verified'] and wrong['released'] is None
        assert wrong['conflict_negotiation']['yielded']==['b']
        after=run(p,'revoked',6,learn=False)
        assert after['released'] is None and not after['conflict_negotiation']['yielded']
        assert after['conflict_negotiation']['pairs'][0]['support']['b']
    finally:db.close()


def test_conflict_history_corruption_rolls_back():
    db=Cooperation()
    try:
        p=SocialPopulation(db,cores(),width=1,credit_policy='isolated-activation-v2')
        for i in range(3):run(p,f'train-{i}',i)
        with db.db:db.db.execute("UPDATE social_episodes_v1 SET receipt_sha='bad' WHERE episode='train-0'")
        with pytest.raises(ContractError,match='conflict history integrity'):
            run(p,'bad',6)
        assert db.db.execute("SELECT count(*) FROM social_episodes_v1 WHERE episode='bad'").fetchone()==(0,)
    finally:db.close()


def test_unequal_support_is_not_negotiated():
    db=Cooperation()
    try:
        p=SocialPopulation(db,[AffineSocialCore('a',[[0.],[0.]],[1.,1.]),
            AffineSocialCore('b',[[0.],[0.]],[1.,0.])],width=1,credit_policy='isolated-activation-v2')
        for i in range(6):
            r=p.run('s',f'case-{i}',[1.],[i],lambda v:(v==(1.,1.),1. if v==(1.,1.) else 0.),
                oracle_id='test',all_active=True,proposal_policy=POLICY)
            assert not r['verified'] and not r['conflict_negotiation']['yielded']
            assert r['proposal_coordination']['conflicts']==[['a','b']]
    finally:db.close()
