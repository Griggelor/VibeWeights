"""Bounded opt-in empty-workspace exploration, preserving legacy receipts."""
import pytest
from vibeweights.abi import ContractError
from vibeweights.coalition import Cooperation
from vibeweights.social_learning import SocialPopulation,AffineSocialCore

def test_empty_workspace_shot_and_historical_identity(tmp_path):
    path=tmp_path/'social.sqlite'
    def pop(db):return SocialPopulation(db,[AffineSocialCore('a',[[0.]],[1.])],
        width=1,credit_policy='isolated-activation-v2')
    def run(p,ep,**kw):
        return p.run('s',ep,[1.],[1.],lambda v:(v==(1.,),v[0]),
            oracle_id='test',seed=7,**kw)
    db=Cooperation(path)
    try:
        p=pop(db)
        old=run(p,'empty',learn=False)
        assert not old['verified'] and old['core_calls']==0 and 'empty_shots' not in old
        new=run(p,'recover',empty_shots=2,member_budget=1,learn=False,shot_recall=True)
        assert new['verified'] and new['shot_ids']==['a'] and new['core_calls']==1
        assert new['empty_shots']=={'budget':2,'triggered':True,'used':1}
        assert new['updates']==[]
        with pytest.raises(ContractError,match='empty workspace shot budget'):
            run(p,'invalid',empty_shots=1,shots=1)
        with pytest.raises(ContractError,match='episode identity'):
            run(p,'recover',empty_shots=1,member_budget=1,learn=False,shot_recall=True)
        for i in range(8):run(p,f'train-{i}',all_active=True)
        active=run(p,'active',empty_shots=2,learn=False)
        assert active['verified'] and not active['shot_ids']
        assert active['empty_shots']=={'budget':2,'triggered':False,'used':0}
    finally:db.close()
    db=Cooperation(path)
    try:
        assert run(pop(db),'recover',empty_shots=2,member_budget=1,learn=False,shot_recall=True)['historical']
    finally:db.close()
