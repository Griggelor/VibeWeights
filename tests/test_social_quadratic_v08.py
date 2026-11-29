"""Local nonlinear utility approximation, persistence and additive neutrality."""
import math
import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation,AffineSocialCore
from vibeweights.social_quadratic import POLICY,features,feature_width
from vibeweights.qwen3_fragments import _hash

def test_quadratic_norm_and_nonunit_guard():
    x=torch.tensor([.6,.8],dtype=torch.float32)
    y=features(x)
    assert y.shape==(feature_width(2),)
    assert y.norm().item()==pytest.approx(1.,abs=1e-6)
    assert not torch.equal(y,features(-x))
    assert torch.allclose(y[2:],features(-x)[2:])
    with pytest.raises(ContractError,match='unit input'):features(x*2)
    with pytest.raises(ContractError,match='width'):feature_width(65)

def test_quadratic_xor_local_reward_and_reopen(tmp_path):
    path=tmp_path/'heads.sqlite'
    def pop(db,policy=POLICY):
        return SocialPopulation(db,[AffineSocialCore('a',[[0.]],[1.])],
            width=2,credit_policy='isolated-activation-v2',head_policy=policy)
    def run(p,session,ep,z,target,**kwargs):
        def oracle(v):return v==(target,),1.-abs(v[0]-target)
        return p.run(session,ep,z,[1.],oracle,oracle_id='test',**kwargs)
    x=1/math.sqrt(2.)
    cases=[([a*x,b*x],float(a==b)) for a,b in [(1,1),(1,-1),(-1,1),(-1,-1)]]
    db=Cooperation(path)
    try:
        p=pop(db);linear=pop(db,'online-sgd-v1')
        for n in range(40):
            for i,(z,t) in enumerate(cases):
                for session,model in [('quadratic',p),('linear',linear)]:
                    r=run(model,session,f'train-{n}-{i}',z,t,all_active=True)
                    assert r['updates'][0]['reward']==(1. if t else -1.)
        assert all(run(p,'quadratic',f'eval-{i}',z,t,learn=False)['verified'] for i,(z,t) in enumerate(cases))
        assert not all(run(linear,'linear',f'eval-{i}',z,t,learn=False)['verified'] for i,(z,t) in enumerate(cases))
        old=p._head('quadratic','a','')[0].clone()
        with pytest.raises(ContractError,match='population changed'):
            run(linear,'quadratic','wrong',cases[0][0],1.,learn=False)
    finally:db.close()
    db=Cooperation(path)
    try:
        p=pop(db)
        assert torch.equal(p._head('quadratic','a','')[0],old)
        grown=p.extend('quadratic',[AffineSocialCore('b',[[0.]],[0.])],
            expected_sha=_hash(p.spec),allow_reference=True)
        assert grown.spec['head_policy']==POLICY and grown._head('quadratic','b','')[0].shape==(5,)
        assert grown._head('quadratic','b','')[0].count_nonzero().item()==0
        assert run(grown,'quadratic','eval-0',cases[0][0],1.,learn=False)['historical']
        rows=db.db.execute('SELECT * FROM social_heads_v1').fetchall()
        with db.db:db.db.execute("UPDATE social_heads_v1 SET weights='[]' WHERE session='quadratic' AND owner='a' AND revision=160")
        with pytest.raises(ContractError,match='head integrity'):
            run(grown,'quadratic','tamper',cases[0][0],1.)
        assert db.db.execute("SELECT 1 FROM social_episodes_v1 WHERE episode='tamper'").fetchone() is None
    finally:db.close()
