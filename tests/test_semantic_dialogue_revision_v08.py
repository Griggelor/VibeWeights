import json
import pytest
from vibeweights.application import Application
from vibeweights.abi import ContractError
from vibeweights.bootstrap import BootstrapExpert,BootstrapSpec
from vibeweights.semantic_dialogue_bridge import parse_replacement
from test_semantic_dialogue_v08 import ROOT,A,B,Q,WORLD,propose,adopt,recall

def test_revision_literal_shape():
    assert parse_replacement('{"value":"west quay"}')=='west quay'
    assert parse_replacement('null') is None
    for s in ('{"subject":"another","value":"west quay"}','{"value":"a","value":"b"}','{"value":2}','{"value":""}'):
        with pytest.raises(ContractError):parse_replacement(s)

def test_exact_revision_and_cold_identity(tmp_path,monkeypatch):
    calls=[]
    def mock(self,payload):
        d=json.loads(payload);calls.append(d)
        assert d['mode']=='revision'
        assert set(d['target'])=={'record','subject','relation'}
        assert A['value'] not in json.dumps(d['target'])
        value=B['value'] if 'correct' in d['utterance'].lower() else 'invented value'
        return dict(expert=self.spec.id,model=self.spec.model,origin='PRETRAINED',transport='LOCAL_TEXT',verified=False,proposal=json.dumps({'value':value}))
    monkeypatch.setattr(BootstrapExpert,'propose',mock)
    teacher=BootstrapExpert(BootstrapSpec('fixture','not-real-model'))
    path=tmp_path/'journal.sqlite'
    with Application(ROOT,journal_path=path,dialogue_owner='alice',dialogue_teacher=teacher,allow_dialogue_text=True) as app:
        a=adopt(app,propose(app,A))
        with pytest.raises(ContractError):app.semantic_fact('Some unrelated statement.',world=WORLD,action='propose',expected=a['record'],interpret_text=True,revision_bound=True)
        p=app.semantic_fact('Correction: put the emergency light inside the western boathouse.',world=WORLD,
                           action='propose',expected=a['record'],interpret_text=True,revision_bound=True)
        assert p['statement']==B and p['status']=='HYPOTHESIS'
        assert recall(app)['statement']==A
        b=adopt(app,p,expected=a['record'])
        assert b['statement']==B
        with pytest.raises(ContractError):app.semantic_fact('Correction: inside the western boathouse.',world=WORLD,
                           action='propose',expected=a['record'],interpret_text=True,revision_bound=True)
        with pytest.raises(ContractError):app.semantic_fact('Correction: inside the western boathouse.',world='wrong',
                           action='propose',expected=b['record'],interpret_text=True,revision_bound=True)
    with Application(ROOT,journal_path=path,dialogue_owner='alice') as app:
        assert recall(app)['record']==b['record']
        assert recall(app)['statement']==B
    assert len(calls)==2
