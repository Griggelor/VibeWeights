import copy
import pytest
from vibeweights.application import Application
from vibeweights.abi import ContractError
from vibeweights.dialogue_learning import pin
from vibeweights.world_learning_material import WorldMaterialGrant,validate
from test_world_belief_v08 import ROOT,act,predict,observe,review,WORLD,SLOT,B
from test_world_competition_v08 import setup,start,end

def test_full_experience_and_stale_revision(tmp_path):
    path=tmp_path/'journal.sqlite'
    def app():return Application(ROOT,journal_path=path,dialogue_owner='alice')
    with app() as a:
        conflict,c1,c2=setup(a)
        for i in range(2):
            c=start(a,conflict,c1,c2,f'Distinct scenario {i}.')
            end(a,c,c1,c2,f'group-{i}','support','conflict')
        selected=act(a,'contest-select',dict(expected=conflict))
        grant=WorldMaterialGrant('grant-495','alice',WORLD,SLOT,selected['current_model'],'a'*64)
        with pytest.raises(ContractError):a.world_learning_material(grant)
        bundle=a.world_learning_material(grant,permit_private_export=True)
        p=bundle['payload']
        assert p['current_hypothesis']['rule']==B and not p['training_authorized'] and not p['empirically_verified']
        assert p['history']['assessment']['verdict']=='conflict'
        assert len(p['comparisons'])==2 and all(len(x['predictions'])==2 for x in p['comparisons'])
        assert all([x['verdict'] for x in c['predictions']]==['support','conflict'] for c in p['comparisons'])
        assert validate(a.dialogue_mode,grant,bundle,permit_private_export=True)==bundle['sha256']
        bad=copy.deepcopy(bundle);bad['payload']['comparisons'].pop();bad['sha256']=pin(bad['payload'])
        with pytest.raises(ContractError):validate(a.dialogue_mode,grant,bad,permit_private_export=True)
        other=WorldMaterialGrant('grant-other','bob',WORLD,SLOT,grant.revision,'a'*64)
        with pytest.raises(ContractError):a.world_learning_material(other,permit_private_export=True)
    with app() as a:
        assert a.world_learning_material(grant,permit_private_export=True)==bundle
        p=predict(a,grant.revision,'New adverse scenario.','Acceleration.')
        o=observe(a,p,'new-source','No acceleration.')
        review(a,o,'conflict')
        with pytest.raises(ContractError):validate(a.dialogue_mode,grant,bundle,permit_private_export=True)

def test_unresolved_not_exportable(tmp_path):
    with Application(ROOT,journal_path=tmp_path/'journal.sqlite',dialogue_owner='alice') as a:
        conflict,c1,c2=setup(a)
        g=WorldMaterialGrant('grant-495','alice',WORLD,SLOT,conflict,'a'*64)
        with pytest.raises(ContractError):a.world_learning_material(g,permit_private_export=True)
