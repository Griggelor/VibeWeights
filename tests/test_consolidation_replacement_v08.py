import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation,AffineSocialCore
from vibeweights.consolidation_replacement import audit_replacement

def test_frozen_group_replacement_and_rare_loss(tmp_path):
    db=Cooperation(tmp_path/'replacement.sqlite')
    try:
        a=AffineSocialCore('a',[[0.,0.],[0.,0.]],[1.,0.])
        b=AffineSocialCore('b',[[0.,0.],[1.,0.]],[0.,0.])
        c=AffineSocialCore('c',[[0.,0.],[0.,0.]],[1.,1.])
        p=SocialPopulation(db,[a,b,c],width=1,credit_policy='isolated-activation-v2',self_credit_policy='directional-v1')
        def oracle(target):
            return lambda v:(v==target,max(-1.,1.-sum(abs(x-y) for x,y in zip(v,target))/2))
        for i in range(16):
            p.run('s',f'train-{i}',[1.],[1.,i],oracle((1.,1.)),oracle_id='learn',all_active=True)
        old=db.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()
        def suite(start,rare=False):
            return [{'family':f'f{i//4}','impulse':[1.],'payload':[2. if rare and i>=4 else 1.,start+i],
                'oracle':oracle((1.,2.) if rare and i>=4 else (1.,1.)),
                'oracle_id':'held','seed':i} for i in range(8)]
        r=audit_replacement(p,'s','c',['a','b'],suite(100),proposal_policy='additive-v1',recall=False,allow_reference=True)
        assert r['reason']=='SUBSTITUTION_EVIDENCE' and r['gates']['causal_replacements']==8
        assert r['gates']['saved_core_calls']==8 and not r['selection_authority']
        r=audit_replacement(p,'s','c',['a','b'],suite(200,True),proposal_policy='additive-v1',recall=False,allow_reference=True)
        assert r['reason']=='RETAIN_PARENTS' and r['families']['f1']['regressions']==4
        assert db.db.execute('SELECT * FROM social_heads_v1 ORDER BY owner,peer,revision').fetchall()==old
        assert db.db.execute('SELECT COUNT(*) FROM social_episodes_v1').fetchone()==(16,)
        assert db.db.execute('SELECT COUNT(*) FROM consolidation_audits_v1').fetchone()==(2,)
        with pytest.raises(ContractError,match='overlaps learning'):
            audit_replacement(p,'s','c',['a','b'],suite(0),proposal_policy='additive-v1',recall=False,allow_reference=True)
        with pytest.raises(ContractError,match='frozen selection exclusions'):
            p.run('s','bad',[1.],[1.,900.],oracle((1.,1.)),oracle_id='held',selection_exclusions=['a','b'])
        x=p.run('s','frozen',[1.],[1.,900.],oracle((1.,1.)),oracle_id='held',learn=False,recall=False,selection_exclusions=['a','b'])
        assert x['members']==['c'] and x['verified']
        assert p.run('s','frozen',[1.],[1.,900.],oracle((1.,1.)),oracle_id='held',learn=False,recall=False,selection_exclusions=['a','b'])['historical']
        with pytest.raises(ContractError,match='identity'):
            p.run('s','frozen',[1.],[1.,900.],oracle((1.,1.)),oracle_id='held',learn=False,recall=False,selection_exclusions=['c'])
    finally:db.close()
