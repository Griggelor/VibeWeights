import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation,AffineSocialCore,_activation_target
from vibeweights.qwen3_fragments import _hash

@pytest.mark.parametrize('delta,expected',[(.25,1.),(-.25,-1.),(0.,0.),(1e-13,0.),(-1e-13,0.)])
def test_directional_target(delta,expected):
    assert _activation_target(delta,'directional-v1')==expected

def test_directional_isolated_only_and_persisted(tmp_path):
    a=AffineSocialCore('a',[[0.]],[1.])
    b=AffineSocialCore('b',[[0.]],[0.])
    path=tmp_path/'credit.sqlite'
    def make(db,policy):
        return SocialPopulation(db,[a,b],width=1,credit_policy='isolated-activation-v2',
                                self_credit_policy=policy)
    oracle=lambda v:(v==(1.,),.25 if v==(1.,) else 0.)
    db=Cooperation(path)
    try:
        with pytest.raises(ContractError,match='self credit'):
            SocialPopulation(db,[a],width=1,self_credit_policy='directional-v1')
        legacy=make(db,'magnitude-v1')
        assert 'self_credit_policy' not in legacy.spec
        r=legacy.run('legacy','case',[1.],[1.],oracle,oracle_id='oracle',all_active=True)
        p=make(db,'directional-v1')
        q=p.run('directional','case',[1.],[1.],oracle,oracle_id='oracle',all_active=True)
        assert r['released']==q['released'] and r['marginal']==q['marginal']
        assert r['oracle_calls']==q['oracle_calls'] and r['core_calls']==q['core_calls']
        assert r['isolated_activation']['credit']=={'a':.25,'b':0.}
        assert q['isolated_activation']['credit']=={'a':1.,'b':0.}
        assert q['isolated_activation']['utility_delta']=={'a':.25,'b':0.}
        assert {k['owner']:k['reward'] for k in q['updates'] if not k['peer']}=={'a':1.,'b':0.}
        assert [u for u in r['updates'] if u['peer']]==[u for u in q['updates'] if u['peer']]
        c=AffineSocialCore('c',[[0.]],[0.])
        grown=p.extend('directional',[c],expected_sha=_hash(p.spec),allow_reference=True)
        assert grown.spec['self_credit_policy']=='directional-v1'
    finally:db.close()
    db=Cooperation(path)
    try:
        p=SocialPopulation(db,[a,b,c],width=1,credit_policy='isolated-activation-v2',self_credit_policy='directional-v1')
        assert p.run('directional','case',[1.],[1.],oracle,oracle_id='oracle',all_active=True)['historical']
        wrong=SocialPopulation(db,[a,b,c],width=1,credit_policy='isolated-activation-v2')
        with pytest.raises(ContractError,match='population changed'):
            wrong.run('directional','new',[1.],[1.],oracle,oracle_id='oracle')
    finally:db.close()
