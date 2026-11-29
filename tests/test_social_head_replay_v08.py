"""Bounded local head replay with committed experience, no routing labels."""
import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation,AffineSocialCore
from vibeweights.qwen3_fragments import _hash


def test_local_replay_own_rewards_and_restart(tmp_path):
    path=tmp_path/'local.sqlite'
    def open_pop(db,policy='local-ridge-replay-v2'):
        return SocialPopulation(db,[AffineSocialCore('a',[[0.]],[1.])],
            width=2,credit_policy='isolated-activation-v2',head_policy=policy)
    def run(p,ep,z,target,**kw):
        def oracle(v):return v==(target,),1.-abs(v[0]-target)
        return p.run('s',ep,z,[1.],oracle,oracle_id='test',**kw)
    db=Cooperation(path)
    try:
        p=open_pop(db)
        for i in range(40):
            positive=i%2==0
            r=run(p,f'train-{i}',[1.,0.] if positive else [0.,1.],1. if positive else 0.,all_active=True)
            assert r['updates'][0]['reward']==(1. if positive else -1.)
            proof=r['updates'][0]['local_replay']
            assert proof['observations']==min(i+1,32)
            assert len(proof['sources'])==min(i,31)
        w,rev,_=p._head('s','a','')
        assert rev==40 and w[0]>.95 and w[1]<-.95
        assert run(p,'positive',[1.,0.],1.,learn=False)['verified']
        assert run(p,'negative',[0.,1.],0.,learn=False)['verified']
        with pytest.raises(ContractError,match='population changed'):
            run(open_pop(db,'online-sgd-v1'),'wrong',[1.,0.],1.)
    finally:db.close()
    db=Cooperation(path)
    try:
        p=open_pop(db)
        assert torch.equal(p._head('s','a','')[0],w)
        grown=p.extend('s',[AffineSocialCore('b',[[0.]],[0.])],expected_sha=_hash(p.spec),allow_reference=True)
        assert grown.spec['head_policy']=='local-ridge-replay-v2'
        assert grown._head('s','b','')[1]==0
        assert run(grown,'positive',[1.,0.],1.,learn=False)['historical']
        with db.db:db.db.execute("UPDATE social_episodes_v1 SET receipt_sha='bad' WHERE episode='train-39'")
        rows=db.db.execute('SELECT * FROM social_heads_v1').fetchall()
        with pytest.raises(ContractError,match='replay evidence integrity'):
            run(grown,'tamper',[1.,0.],1.,all_active=True)
        assert db.db.execute('SELECT * FROM social_heads_v1').fetchall()==rows
        assert not db.db.execute("SELECT 1 FROM social_episodes_v1 WHERE episode='tamper'").fetchone()
    finally:db.close()


def test_peer_replay_only_uses_own_edge():
    db=Cooperation()
    try:
        p=SocialPopulation(db,[AffineSocialCore('a',[[0.],[0.]],[1.,0.]),
                              AffineSocialCore('b',[[0.],[0.]],[0.,.25])],
            width=1,credit_policy='isolated-activation-v2',head_policy='local-ridge-replay-v2')
        def oracle(v):return v==(1.,.25),max(-1.,1.-sum(abs(a-b) for a,b in zip(v,(1.,.25)))/2)
        for i in range(4):
            r=p.run('s',f'train-{i}',[1.],[1.],oracle,oracle_id='test',all_active=True)
            edges=[v for v in r['updates'] if v['peer']]
            assert len(edges)==2 and all(v['local_replay']['observations']==i+1 for v in edges)
            assert all(len(v['local_replay']['sources'])==i for v in edges)
        assert p._head('s','a','b')[0].item()>.9
        assert p._head('s','b','')[0].item()<.35
        r=p.run('s','test',[1.],[1.],oracle,oracle_id='test',learn=False)
        assert r['verified'] and r['self_activated']==['a']
        assert [(v['owner'],v['peer']) for v in r['events'] if v['kind']=='INVITE']==[('a','b')]
    finally:db.close()
