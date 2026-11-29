"""Only verified causal shot harm may produce opt-in negative partner evidence."""
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation, AffineSocialCore

def oracle(target):
    def evaluate(value):
        return value==target,max(-1.,1.-sum(abs(a-b) for a,b in zip(value,target))/2.)
    return evaluate

def population(db,peer_output=.25):
    return SocialPopulation(db,[AffineSocialCore('owner',[[0.],[0.]],[1.,0.]),
        AffineSocialCore('peer',[[0.],[0.]],[0.,peer_output])],
        width=2,credit_policy='isolated-activation-v2')

def run(pop,session,ep,target,policy='legacy-v1'):
    return pop.run(session,ep,[.5,.5],[1.],oracle(target),oracle_id='test',
        shots=2,seed=7,peer_credit_policy=policy)

def negative(r):
    return [(v['owner'],v['peer']) for v in r['updates'] if v['peer'] and v['reward']<0]

def test_counterfactual_verified_harm_and_legacy_restart(tmp_path):
    path=tmp_path/'credit.sqlite'
    db=Cooperation(path)
    try:
        p=population(db)
        old=run(p,'legacy','a',(1.,0.))
        new=run(p,'new','a',(1.,0.),'counterfactual-shot-v1')
        assert not old['verified'] and old['without']['peer']['verified']
        assert old['oracle_calls']==new['oracle_calls'] and old['core_calls']==new['core_calls']
        assert negative(old)==[] and negative(new)==[('owner','peer')]
        assert new['peer_credit_policy']=='counterfactual-shot-v1'
        assert 'peer_credit_policy' not in old
        with pytest.raises(ContractError,match='episode identity'):
            run(p,'new','a',(1.,0.))
    finally:db.close()
    db=Cooperation(path)
    try:
        assert run(population(db),'new','a',(1.,0.),'counterfactual-shot-v1')['historical']
    finally:db.close()

def test_no_negative_from_unverified_counterfactual_or_positive_cooperation():
    db=Cooperation()
    try:
        p=population(db,-.25)
        r=run(p,'s','unverified',(1.,.5),'counterfactual-shot-v1')
        assert not r['verified'] and r['marginal']['peer']<0 and not r['without']['peer']['verified']
        assert negative(r)==[]
        p=population(db,.25)
        r=run(p,'positive','joint',(1.,.25),'counterfactual-shot-v1')
        assert r['verified'] and negative(r)==[]
        assert sum(v['reward']>0 and bool(v['peer']) for v in r['updates'])==2
        with pytest.raises(ContractError,match='peer credit policy'):
            run(p,'invalid','a',(1.,0.),'unknown')
    finally:db.close()
