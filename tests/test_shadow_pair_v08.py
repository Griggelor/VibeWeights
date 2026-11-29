"""Verified shadow cooperation learns peer edges but is not released provenance."""
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation,AffineSocialCore
from vibeweights.qwen3_fragments import _hash

def oracle(target):
    return lambda v:(v==target,max(-1.,1.-sum(abs(a-b) for a,b in zip(v,target))/2))

def test_verified_pair_isolation_and_history(tmp_path):
    path=tmp_path/'pair.sqlite'
    a=AffineSocialCore('a',[[0.],[0.]],[1.,0.])
    b=AffineSocialCore('b',[[0.],[0.]],[0.,.25])
    def pop(db,cores):return SocialPopulation(db,cores,width=1,credit_policy='isolated-activation-v2')
    db=Cooperation(path)
    try:
        p=pop(db,[a])
        for i in range(12):
            p.run('s',f'train-{i}',[1.],[1.],oracle((1.,0.)),oracle_id='test',all_active=True)
        p=p.extend('s',[b],expected_sha=_hash(p.spec),allow_reference=True)
        baseline=p.run('s','before',[1.],[1.],oracle((1.,.25)),oracle_id='test',learn=False)
        r=p.run('s','pair',[1.],[1.],oracle((1.,.25)),oracle_id='test',
            local_probe=True,local_probe_pair=True,member_budget=2)
        assert not r['verified'] and r['released'] is None and r['candidate']==baseline['candidate']
        assert r['members']==['a'] and set(r['contributions'])=={'a'}
        assert r['core_calls']==baseline['core_calls']+1 and r['oracle_calls']==baseline['oracle_calls']+2
        q=r['local_probe']['pair']
        assert q['peer']=='a' and q['compatible'] and q['credited']
        assert q['assessment']=={'verified':True,'utility':1.}
        assert all(v>0 for v in q['marginal'].values())
        assert {(u['owner'],u['peer']) for u in r['updates'] if u['peer']}=={('a','b'),('b','a')}
        with pytest.raises(ContractError,match='local pair probe policy'):
            p.run('s','bad',[1.],[1.],oracle((1.,.25)),oracle_id='test',local_probe_pair=True)
        with pytest.raises(ContractError,match='episode identity'):
            p.run('s','pair',[1.],[1.],oracle((1.,.25)),oracle_id='test',local_probe=True,member_budget=2)
    finally:db.close()
    db=Cooperation(path)
    try:
        p=pop(db,[a,b])
        assert p.run('s','pair',[1.],[1.],oracle((1.,.25)),oracle_id='test',
            local_probe=True,local_probe_pair=True,member_budget=2)['historical']
        assert p._head('s','a','b')[1]==1 and p._head('s','b','a')[1]==1
    finally:db.close()

def test_shadow_pair_overlap_and_unverified_do_not_create_edges(tmp_path):
    db=Cooperation(tmp_path/'reject.sqlite')
    try:
        a=AffineSocialCore('a',[[0.],[0.]],[1.,0.])
        for session,b in [('overlap',AffineSocialCore('b',[[0.],[0.]],[1.,0.])),
                          ('wrong',AffineSocialCore('b',[[0.],[0.]],[0.,-.25]))]:
            p=SocialPopulation(db,[a],width=1,credit_policy='isolated-activation-v2')
            for i in range(12):
                p.run(session,f'train-{i}',[1.],[1.],oracle((1.,0.)),oracle_id='test',all_active=True)
            p=p.extend(session,[b],expected_sha=_hash(p.spec),allow_reference=True)
            r=p.run(session,'try',[1.],[1.],oracle((1.,.25)),oracle_id='test',
                local_probe=True,local_probe_pair=True)
            q=r['local_probe']['pair']
            assert q['peer']=='a' and not q['credited'] and not any(u['peer'] for u in r['updates'])
            if session=='overlap':assert not q['compatible'] and q['assessment'] is None
            else:assert q['compatible'] and not q['assessment']['verified']
            assert r['released'] is None and r['members']==['a']
    finally:db.close()
