"""Learned alternatives reduce actual forwards; disagreement revokes deference."""
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation,AffineSocialCore
from vibeweights.social_deference import POLICY


def cores():
    return [AffineSocialCore('a',[[1.,0.]],[0.]),AffineSocialCore('b',[[0.,0.]],[1.])]


def run(p,episode,payload,**kw):
    target=payload[0]
    def oracle(v):return v==(float(target),),max(-1.,1.-abs(v[0]-target))
    return p.run('s',episode,[1.],payload,oracle,oracle_id='test',proposal_policy=POLICY,**kw)


def test_deference_uses_distinct_learning_evidence_and_reprobe_revokes(tmp_path):
    path=tmp_path/'social.sqlite';db=Cooperation(path)
    try:
        p=SocialPopulation(db,cores(),width=1,credit_policy='isolated-activation-v2')
        for i in range(12):
            r=run(p,f'train-{i}',[1.,0.],all_active=True)
            assert r['verified'] and r['core_calls']==2
        # Evaluation-only observations must not teach the memory.
        for i in range(5):run(p,f'ignored-{i}',[1.,float(i+1)],all_active=True,learn=False)
        r=run(p,'insufficient',[1.,8.],learn=False)
        assert r['core_calls']==2 and not r['peer_deference']['yielded']
        for i in (1,2):run(p,f'distinct-{i}',[1.,float(i)],all_active=True)
        r=run(p,'saved',[1.,9.],learn=False)
        assert r['verified'] and r['core_calls']==1 and len(r['peer_deference']['yielded'])==1
        assert len(r['peer_deference']['pairs'][0]['agree'])==3
    finally:db.close()
    db=Cooperation(path)
    try:
        p=SocialPopulation(db,cores(),width=1,credit_policy='isolated-activation-v2')
        assert run(p,'saved',[1.,9.],learn=False)=={**r,'historical':True}
        reprobe=run(p,'disagree',[2.,10.],shots=1,seed=1)
        assert reprobe['core_calls']==2 and len(reprobe['peer_deference']['yielded'])==1
        # Disagreement is evidence even if the total result failed.
        after=run(p,'revoked',[1.,11.],learn=False)
        assert after['core_calls']==2 and not after['peer_deference']['yielded']
        assert after['peer_deference']['pairs'][0]['disagree']
    finally:db.close()


def test_deference_history_corruption_fails_closed():
    db=Cooperation()
    try:
        p=SocialPopulation(db,cores(),width=1,credit_policy='isolated-activation-v2')
        for i in range(12):run(p,f'train-{i}',[1.,float(i)],all_active=True)
        with db.db:db.db.execute("UPDATE social_episodes_v1 SET receipt_sha='bad' WHERE episode='train-0'")
        with pytest.raises(ContractError,match='deference history integrity'):
            run(p,'invalid',[1.,30.],learn=False)
        assert db.db.execute("SELECT count(*) FROM social_episodes_v1 WHERE episode='invalid'").fetchone()==(0,)
    finally:db.close()
