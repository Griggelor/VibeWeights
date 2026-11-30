import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation,AffineSocialCore
from vibeweights.social_composite import negotiate,POLICY
from vibeweights.social_proposals import coordinate

def test_exact_partition_ticket_and_ambiguous_abstention():
    proposals={'a':[1.,0.,0.],'b':[0.,-1.,0.],'c':[1.,-1.,0.],'d':[0.,0.,1.]}
    outcomes=set()
    for seed in range(32):
        p,r=negotiate(proposals,['c'],seed=seed,session='s',episode='e')
        assert len(r['components'])==1
        outcomes.add(r['components'][0]['chosen'])
        c,t=coordinate(p,['c'],seed=seed,session='s',episode='e')
        assert not t['conflicts'] and [sum(v[i] for v in c.values()) for i in range(3)]==[1.,-1.,1.]
        assert negotiate(dict(reversed(list(proposals.items()))),['c'],seed=seed,session='s',episode='e')==(p,r)
    assert outcomes=={'wide','pieces'}
    for other,shots in [({**proposals,'e':[-1.,0.,0.]},['c']), (proposals,['b','c'])]:
        p,r=negotiate(other,shots,seed=7,session='s',episode='e')
        assert p==other and not r['components']

def test_composite_real_receipt_and_frozen_identity(tmp_path):
    db=Cooperation(tmp_path/'composite.sqlite')
    try:
        cores=[AffineSocialCore('a',[[0.],[0.]],[1.,0.]),AffineSocialCore('b',[[0.],[0.]],[0.,-1.]),
            AffineSocialCore('c',[[0.],[0.]],[1.,-1.])]
        p=SocialPopulation(db,cores,width=1,credit_policy='isolated-activation-v2')
        oracle=lambda v:(v==(1.,-1.),max(-1.,1.-sum(abs(a-b) for a,b in zip(v,(1.,-1.)))/2))
        r=p.run('s','composite',[1.],[1.],oracle,oracle_id='held',all_active=True,proposal_policy=POLICY)
        assert r['verified'] and r['released']==[1.,-1.] and r['core_calls']==3
        assert r['evaluated_members']==['a','b','c'] and r['composite_negotiation']['components']
        assert len(r['members']) in (1,2) and set(r['isolated_activation']['solo'])=={'a','b','c'}
        assert p.run('s','composite',[1.],[1.],oracle,oracle_id='held',all_active=True,proposal_policy=POLICY)['historical']
        with pytest.raises(ContractError,match='episode identity'):
            p.run('s','composite',[1.],[1.],oracle,oracle_id='held',all_active=True,proposal_policy='learned-deference-v2')
        old=p.run('s','legacy',[1.],[1.],oracle,oracle_id='held',all_active=True,proposal_policy='learned-deference-v2')
        assert not old['verified'] and old['core_calls']==3
    finally:db.close()
