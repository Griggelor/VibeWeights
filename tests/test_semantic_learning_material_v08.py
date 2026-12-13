import copy
import pytest
from vibeweights.application import Application
from vibeweights.abi import ContractError
from vibeweights.dialogue_learning import pin
from vibeweights.semantic_learning_material import MaterialGrant,validate
from test_semantic_dialogue_v08 import ROOT,A,B,WORLD,propose,adopt

def grant(rid,owner='alice',world=WORLD):
    return MaterialGrant('grant-481',owner,world,(rid,),'a'*64,24)

def test_current_source_and_cold_bundle(tmp_path):
    path=tmp_path/'journal.sqlite'
    with Application(ROOT,journal_path=path,dialogue_owner='alice') as app:
        h=propose(app,A)
        with pytest.raises(ContractError):app.semantic_learning_material(grant(h['record']),permit_private_export=True)
        a=adopt(app,h);g=grant(a['record'])
        with pytest.raises(ContractError):app.semantic_learning_material(g)
        bundle=app.semantic_learning_material(g,permit_private_export=True)
        p=bundle['payload'];lesson=p['lessons'][0]
        assert lesson['current_assertion']==A and A['value'] in lesson['source_utterance']
        assert lesson['revision']==a['record'] and p['training_authorized'] is False
        assert p['global_sharing'] is False and p['evaluation_material_present'] is False
        assert validate(app.dialogue_mode,g,bundle,permit_private_export=True)==bundle['sha256']
        bad=copy.deepcopy(bundle);bad['payload']['lessons'][0]['target_sentence']='tampered'
        bad['sha256']=pin(bad['payload'])
        with pytest.raises(ContractError):validate(app.dialogue_mode,g,bad,permit_private_export=True)
        for other in (grant(a['record'],'bob'),grant(a['record'],world='other')):
            with pytest.raises(ContractError):app.semantic_learning_material(other,permit_private_export=True)
    with Application(ROOT,journal_path=path,dialogue_owner='alice') as app:
        assert app.semantic_learning_material(g,permit_private_export=True)==bundle
        b=adopt(app,propose(app,B,expected=a['record']),expected=a['record'])
        with pytest.raises(ContractError):validate(app.dialogue_mode,g,bundle,permit_private_export=True)
        fresh=app.semantic_learning_material(grant(b['record']),permit_private_export=True)
        assert fresh['payload']['lessons'][0]['current_assertion']==B
        assert fresh['sha256']!=bundle['sha256']
def test_grant_validation():
    for ids in ((),(1,1),(True,)):
        with pytest.raises(ContractError):MaterialGrant('grant','alice',WORLD,ids,'a'*64,24)
    with pytest.raises(ContractError):MaterialGrant('grant','alice',WORLD,(1,),'invalid',24)
    with pytest.raises(ContractError):MaterialGrant('grant','alice',WORLD,(1,),'a'*64,24,usage='global')
