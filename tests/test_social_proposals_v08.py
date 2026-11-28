"""Exact communication alternatives, not an oracle-based selector."""
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation,AffineSocialCore
from vibeweights.social_proposals import coordinate,POLICY


def test_equal_proposals_elect_without_scores_and_suppress_conflicting_shot():
    p={'a':[1.,0.],'b':[0.,.25],'c':[0.,.25],'d':[0.,.75]}
    winners=set()
    for seed in range(32):
        committed,t=coordinate(p,['c','d'],seed=seed,session='s',episode='e')
        assert len(committed)==2 and committed['a']==[1.,0.]
        winner=next(k for k in committed if k!='a');winners.add(winner)
        assert committed[winner]==[0.,.25]
        assert t['withdrawn_shots']==['d'] and not t['conflicts']
        assert coordinate(dict(reversed(list(p.items()))),['d','c'],seed=seed,session='s',episode='e')==(committed,t)
    assert winners=={'b','c'}


def test_conflicting_regular_proposals_never_released_even_if_oracle_accepts_sum():
    db=Cooperation()
    try:
        p=SocialPopulation(db,[AffineSocialCore('a',[[0.]],[1.]),AffineSocialCore('b',[[0.]],[2.])],
            width=1,credit_policy='isolated-activation-v2')
        r=p.run('s','conflict',[1.],[1.],lambda v:(v==(3.,),1. if v==(3.,) else 0.),
                oracle_id='test',all_active=True,proposal_policy=POLICY)
        assert r['candidate']==[3.] and r['released'] is None and not r['verified']
        assert r['proposal_coordination']['conflicts']==[['a','b']]
        assert not any(u['reward']>0 for u in r['updates'] if u['peer'])
    finally:db.close()


def test_alternatives_keep_isolated_learning_and_real_cost_after_restart(tmp_path):
    path=tmp_path/'social.sqlite'
    cores=[AffineSocialCore('a',[[0.],[0.]],[1.,0.]),AffineSocialCore('b',[[0.],[0.]],[0.,.25]),
           AffineSocialCore('c',[[0.],[0.]],[0.,.25])]
    def oracle(v):return v==(1.,.25),max(-1.,1.-sum(abs(a-b) for a,b in zip(v,(1.,.25)))/2)
    def run(p,ep,**kw):
        return p.run('s',ep,[1.],[1.],oracle,oracle_id='test',all_active=True,**kw)
    db=Cooperation(path)
    try:
        p=SocialPopulation(db,cores,width=1,credit_policy='isolated-activation-v2')
        old=run(p,'old')
        assert not old['verified'] and old['core_calls']==3
        r=run(p,'coordinated',proposal_policy=POLICY)
        assert r['verified'] and r['released']==[1.,.25] and r['core_calls']==3
        assert r['evaluated_members']==['a','b','c'] and len(r['members'])==2
        assert len(r['contributions'])==2 and r['oracle_calls']==7
        assert all(r['isolated_activation']['credit'][k]>0 for k in ('a','b','c'))
        loser=next(k for k in ('b','c') if k not in r['members'])
        assert not any(u['peer'] and loser in (u['owner'],u['peer']) for u in r['updates'])
    finally:db.close()
    db=Cooperation(path)
    try:
        p=SocialPopulation(db,cores,width=1,credit_policy='isolated-activation-v2')
        assert run(p,'coordinated',proposal_policy=POLICY)=={**r,'historical':True}
        with pytest.raises(ContractError,match='episode identity'):
            run(p,'coordinated')
        assert run(p,'old')['historical']
    finally:db.close()
