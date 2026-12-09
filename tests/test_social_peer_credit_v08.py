import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation,AffineSocialCore
from vibeweights.social_peer_credit import POLICY


def episode(store,values,target,*,learn=True,policy=POLICY,episode='one'):
    cores=[AffineSocialCore(k,[[0.] for _ in v],v) for k,v in values.items()]
    p=SocialPopulation(store,cores,width=1,credit_policy='isolated-activation-v2')
    def oracle(v):
        return v==tuple(target),max(-1.,1.-sum(abs(a-b) for a,b in zip(v,target)))
    return p.run('s',episode,(1.,),(0.,),oracle,oracle_id='test-oracle',
                 all_active=True,learn=learn,proposal_policy='exact-alternatives-v1',
                 peer_credit_policy=policy)


def edges(r):
    return {(x['owner'],x['peer']):(x['reward'],x['reason'])
            for x in r['coordinated_peer_credit']['edges']}


def test_duplicate_peer_is_cost_not_necessary(tmp_path):
    store=Cooperation(tmp_path/'social.sqlite')
    try:
        r=episode(store,{'a':[1.,0.],'b':[1.,0.]},[1.,0.])
        assert r['verified'] and r['core_calls']==2 and len(r['members'])==1
        assert edges(r)=={('a','b'):(-1.,'VERIFIED_OVERLAP_REDUNDANT'),
                          ('b','a'):(-1.,'VERIFIED_OVERLAP_REDUNDANT')}
        assert all(x['assessment']['verified'] for x in r['coordinated_peer_credit']['removals'].values())
        assert r['coordinated_peer_credit']['native_calls']==0
        assert r['oracle_calls']==7
        assert len(r['updates'])==4
        assert all(x['reward']>0 for x in r['updates'] if x['peer']=='')
    finally:store.close()
    store=Cooperation(tmp_path/'social.sqlite')
    try:
        replay=episode(store,{'a':[1.,0.],'b':[1.,0.]},[1.,0.])
        assert replay['historical'] and edges(replay)==edges(r)
        assert store.db.execute('SELECT COUNT(*) FROM social_heads_v1').fetchone()[0]==4
    finally:store.close()


@pytest.mark.parametrize('values,target,expected',[
    ({'a':[1.,0.],'b':[0.,1.]},[1.,1.],
     {('a','b'):(1.,'VERIFIED_BOTH_NEEDED'),('b','a'):(1.,'VERIFIED_BOTH_NEEDED')}),
    ({'a':[1.,0.],'b':[-1.,0.]},[1.,0.],
     {('a','b'):(-1.,'VERIFIED_REMOVAL_REPAIRS')}),
    ({'a':[1.,0.],'b':[-1.,0.]},[0.,1.],{}),
])
def test_counterfactual_verified_edges(tmp_path,values,target,expected):
    store=Cooperation(tmp_path/'social.sqlite')
    try:
        r=episode(store,values,target)
        assert edges(r)==expected
        assert r['core_calls']==2
        assert r['coordinated_peer_credit']['oracle_calls']==2
    finally:store.close()


def test_frozen_evaluation_does_not_assess_or_update_edges(tmp_path):
    store=Cooperation(tmp_path/'social.sqlite')
    try:
        r=episode(store,{'a':[1.,0.],'b':[0.,1.]},[1.,1.],learn=False)
        assert r['verified'] and not r['updates']
        assert 'coordinated_peer_credit' not in r
        assert store.db.execute('SELECT COUNT(*) FROM social_heads_v1').fetchone()[0]==0
    finally:store.close()


def test_new_policy_refuses_unqualified_coordination(tmp_path):
    store=Cooperation(tmp_path/'social.sqlite')
    try:
        p=SocialPopulation(store,[AffineSocialCore('a',[[1.]],[0.])],width=1,
                           credit_policy='isolated-activation-v2')
        with pytest.raises(ContractError,match='exact alternatives'):
            p.run('s','one',(1.,),(1.,),lambda v:(True,1.),oracle_id='test',
                  peer_credit_policy=POLICY)
    finally:store.close()
