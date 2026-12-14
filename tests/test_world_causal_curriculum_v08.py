import copy
import pytest
from vibeweights.application import Application
from vibeweights.abi import ContractError
from vibeweights.dialogue_learning import pin
from vibeweights.world_learning_material import WorldMaterialGrant
from vibeweights.world_causal_curriculum import compile_curriculum,validate_curriculum
from test_world_belief_v08 import ROOT,act,predict,observe,review,WORLD,SLOT,B
from test_world_competition_v08 import setup,start,end

def test_curriculum_lineage_and_invalidation(tmp_path):
    with Application(ROOT,journal_path=tmp_path/'journal.sqlite',dialogue_owner='alice') as a:
        conflict,c1,c2=setup(a)
        for i in range(2):
            c=start(a,conflict,c1,c2,f'Distinct scenario {i}.')
            end(a,c,c1,c2,f'group-{i}','support','conflict')
        selected=act(a,'contest-select',dict(expected=conflict))
        g=WorldMaterialGrant('grant-501','alice',WORLD,SLOT,selected['current_model'],'a'*64)
        bundle=a.world_learning_material(g,permit_private_export=True)
        with pytest.raises(ContractError):compile_curriculum(a.dialogue_mode,g,bundle)
        c=compile_curriculum(a.dialogue_mode,g,bundle,permit_private_export=True)
        arms=c['payload']['curricula']
        assert len(arms['rule-only'])==len(arms['experience'])==4
        assert B in arms['experience'][0]['target']
        assert 'earlier hypothesis is conflicted' in arms['experience'][1]['target']
        assert all('Prediction from candidate two.' not in x['target'] for x in arms['experience'])
        assert all('Prediction from candidate one.' in x['target'] for x in arms['experience'][2:])
        assert not c['payload']['training_authorized']
        assert validate_curriculum(a.dialogue_mode,g,bundle,c,permit_private_export=True)==c['sha256']
        bad=copy.deepcopy(c);bad['payload']['curricula']['experience'][2]['target']='tampered'
        bad['sha256']=pin(bad['payload'])
        with pytest.raises(ContractError):validate_curriculum(a.dialogue_mode,g,bundle,bad,permit_private_export=True)
        p=predict(a,g.revision,'New adverse scenario.','Acceleration.')
        o=observe(a,p,'new-source','No acceleration.')
        review(a,o,'conflict')
        with pytest.raises(ContractError):validate_curriculum(a.dialogue_mode,g,bundle,c,permit_private_export=True)
