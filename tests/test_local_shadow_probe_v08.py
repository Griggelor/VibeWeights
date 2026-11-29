"""Shadow practice never changes the current coalition or fabricates peer evidence."""
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation,AffineSocialCore,LOCAL_PROBE_REVISION_LIMIT
from vibeweights.qwen3_fragments import _hash

def test_local_shadow_probe_isolation_budget_restart(tmp_path):
    path=tmp_path/'social.sqlite'
    a=AffineSocialCore('a',[[0.]],[1.])
    b=AffineSocialCore('b',[[0.]],[1.])
    def pop(db,cores):return SocialPopulation(db,cores,width=1,credit_policy='isolated-activation-v2')
    def run(p,ep,**kw):
        return p.run('s',ep,[1.],[1.],lambda v:(v==(1.,),1.-abs(v[0]-1.)),
            oracle_id='test',seed=7,**kw)
    db=Cooperation(path)
    try:
        p=pop(db,[a])
        for i in range(8):run(p,f'train-{i}',all_active=True)
        p=p.extend('s',[b],expected_sha=_hash(p.spec),allow_reference=True)
        baseline=run(p,'baseline',learn=False)
        assert baseline['verified'] and baseline['members']==['a']
        blocked=run(p,'blocked',local_probe=True,member_budget=1)
        assert blocked['local_probe']['owner'] is None and blocked['core_calls']==1
        trial=run(p,'practice',local_probe=True,member_budget=2)
        assert trial['verified'] and trial['released']==baseline['released']
        assert trial['members']==['a'] and set(trial['contributions'])=={'a'}
        assert trial['local_probe']['owner']=='b'
        assert trial['local_probe']['observation']['credit']==1.
        assert trial['core_calls']==2 and trial['oracle_calls']==baseline['oracle_calls']+1
        assert [(u['owner'],u['peer']) for u in trial['updates']]==[('a',''),('b','')]
        assert p._head('s','b','')[1]==1 and p._head('s','a','b')[1]==0
        with pytest.raises(ContractError,match='local probe policy'):
            run(p,'invalid',learn=False,local_probe=True)
        with pytest.raises(ContractError,match='episode identity'):
            run(p,'practice',member_budget=2)
    finally:db.close()
    db=Cooperation(path)
    try:
        p=pop(db,[a,b])
        assert run(p,'practice',local_probe=True,member_budget=2)['historical']
        assert p._head('s','b','')[1]==1
        for i in range(LOCAL_PROBE_REVISION_LIMIT):
            run(p,f'all-{i}',all_active=True)
        result=run(p,'mature',local_probe=True)
        assert not result['local_probe']['requests'] and result['local_probe']['owner'] is None
    finally:db.close()

def test_shadow_negative_reward_does_not_change_release(tmp_path):
    db=Cooperation(tmp_path/'negative.sqlite')
    try:
        a=AffineSocialCore('a',[[0.]],[1.]);b=AffineSocialCore('b',[[0.]],[0.])
        p=SocialPopulation(db,[a,b],width=1,credit_policy='isolated-activation-v2')
        r=p.run('s','first',[1.],[1.],lambda v:(v==(1.,),1.-abs(v[0]-1.)),
            oracle_id='test',local_probe=True,member_budget=1)
        assert r['members']==[] and r['released'] is None
        assert r['core_calls']==1 and r['local_probe']['owner'] in ('a','b')
        assert len(r['updates'])==1 and not r['updates'][0]['peer']
    finally:db.close()
