import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation,AffineSocialCore
from vibeweights.social_selection import evaluate_selection,apply_selection,residency_snapshot,ARCHIVED,ACTIVE
from vibeweights import social_revisions
from vibeweights.qwen3_fragments import _hash

def test_evolution_archive_preserves_history_and_reactivation(tmp_path):
    path=tmp_path/'social.sqlite'
    a=AffineSocialCore('a',[[0.]],[1.])
    b=AffineSocialCore('b',[[0.]],[0.])
    def pop(d):return SocialPopulation(d,[a,b],width=1,credit_policy='isolated-activation-v2',self_credit_policy='directional-v1')
    def oracle(v):return (v==(1.,),1.-abs(v[0]-1.))
    def cases(start):
        return [{'family':f'f{i//4}','impulse':[1.],'payload':[start+i],'oracle':oracle,'oracle_id':'holdout','seed':i} for i in range(8)]
    db=Cooperation(path)
    try:
        p=pop(db)
        for i in range(12):p.run('s',f'train-{i}',[1.],[i],oracle,oracle_id='learn',all_active=True)
        old_heads=db.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()
        before_count=db.db.execute('SELECT COUNT(*) FROM social_episodes_v1').fetchone()[0]
        with pytest.raises(ContractError,match='overlaps learning'):evaluate_selection(p,'s','b',cases(0),dependencies_clear=True)
        rare=evaluate_selection(p,'s','a',cases(100),dependencies_clear=True)
        assert rare['proposed']==ACTIVE and any(v['regressions'] for v in rare['families'].values())
        report=evaluate_selection(p,'s','b',cases(100),dependencies_clear=True)
        assert report['proposed']==ARCHIVED and report['metrics']['distinct_evaluated_inputs']==12
        assert db.db.execute('SELECT COUNT(*) FROM social_episodes_v1').fetchone()[0]==before_count
        assert db.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()==old_heads
        assert all(r['included']['source']==r['excluded']['source']==report['source'] for r in report['pairs'])
        state=apply_selection(p,'s',report['id'],expected_revision=0)
        assert state['archived']==['b']
        with pytest.raises(ContractError,match='stale evidence'):apply_selection(p,'s',report['id'],expected_revision=0)
        assert p.run('s','train-0',[1.],[0],oracle,oracle_id='learn',all_active=True)['historical']
        r=p.run('s','post',[1.],[200],oracle,oracle_id='learn',all_active=True)
        assert r['members']==['a'] and 'b' not in r['scores'] and r['residency']==state
        assert p.spec['cores']['b']==b.artifact_sha256
        with pytest.raises(ContractError,match='frozen selection'):
            p.run('s','invalid',[1.],[201],oracle,oracle_id='learn',selection_intervention=('b','include'))
        # New variant is additive; archive persists across population revision.
        c=AffineSocialCore('c',[[0.]],[0.])
        p=p.extend('s',[c],expected_sha=_hash(p.spec),allow_reference=True)
        r=p.run('s','grown',[1.],[202],oracle,oracle_id='learn',all_active=True)
        assert 'b' not in r['members'] and 'c' in r['members']
    finally:db.close()
    db=Cooperation(path)
    try:
        p=SocialPopulation(db,[a,b,c],width=1,credit_policy='isolated-activation-v2',self_credit_policy='directional-v1')
        assert residency_snapshot(db.db,'s',social_revisions.history(db.db,'s'))['archived']==['b']
        assert p.run('s','post',[1.],[200],oracle,oracle_id='learn',all_active=True)['historical']
        db.db.execute("DELETE FROM social_selection_events_v1 WHERE session='s'");db.db.commit()
        with pytest.raises(ContractError,match='journal head'):
            p.run('s','tamper',[1.],[203],oracle,oracle_id='learn')
    finally:db.close()

def test_archive_requires_exposure_and_host_dependency_gate(tmp_path):
    db=Cooperation(tmp_path/'gate.sqlite')
    try:
        a=AffineSocialCore('a',[[0.]],[1.]);b=AffineSocialCore('b',[[0.]],[0.])
        p=SocialPopulation(db,[a,b],width=1,credit_policy='isolated-activation-v2',self_credit_policy='directional-v1')
        oracle=lambda v:(v==(1.,),1.-abs(v[0]-1.))
        for i in range(5):p.run('s',f'train-{i}',[1.],[i],oracle,oracle_id='learn',all_active=True)
        cases=[{'family':f'f{i//4}','impulse':[1.],'payload':[100+i],'oracle':oracle,'oracle_id':'held','seed':i} for i in range(8)]
        r=evaluate_selection(p,'s','b',cases,dependencies_clear=True)
        assert r['proposed']==ACTIVE
        for i in range(5,12):p.run('s',f'train-{i}',[1.],[i],oracle,oracle_id='learn',all_active=True)
        r=evaluate_selection(p,'s','b',cases,dependencies_clear=False)
        assert r['proposed']==ACTIVE
        with pytest.raises(ContractError,match='no transition'):apply_selection(p,'s',r['id'],expected_revision=0)
    finally:db.close()
