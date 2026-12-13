import json
from pathlib import Path
import pytest
from vibeweights.application import Application
from vibeweights.abi import ContractError
from vibeweights.semantic_dialogue_bridge import parse
from test_dialogue_application_v08 import teacher_fixture
# parser independent of legacy relation fixture
def test_strict_linguistic_parse():
    assert parse('{"subject":"Velmora lantern","relation":"location","value":"east stairwell"}','propose')['value']=='east stairwell'
    assert parse('null','recall') is None
    assert parse('{"record":2}','recall')==2
    for raw in ('{"record":true}','{"record":2,"record":3}','{"record":2,"value":"leak"}','{"record":NaN}','Answer: {"record":2}'):
        with pytest.raises(ContractError):parse(raw,'recall')
# Fixture uses the existing local text transport, not real model evidence.
def test_authorized_semantic_bridge(tmp_path,monkeypatch):
    from vibeweights.bootstrap import BootstrapExpert,BootstrapSpec
    from test_semantic_dialogue_v08 import ROOT,A,Q,WORLD
    calls=[]
    def propose(self,payload):
        d=json.loads(payload);calls.append(d)
        if d['mode']=='propose':
            assert set(d)=={'contract','mode','instruction','utterance'}
            raw=json.dumps(A)
        else:
            assert all(set(c)=={'record','subject','relation'} for c in d['candidates'])
            assert all(A['value'] not in json.dumps(c) for c in d['candidates'])
            raw='null' if 'unknown' in d['utterance'] else json.dumps({'record':d['candidates'][0]['record']})
        return dict(expert=self.spec.id,model=self.spec.model,origin='PRETRAINED',transport='LOCAL_TEXT',verified=False,proposal=raw)
    monkeypatch.setattr(BootstrapExpert,'propose',propose)
    teacher=BootstrapExpert(BootstrapSpec('fixture','not-real-model'))
    with Application(ROOT,journal_path=tmp_path/'journal.sqlite',dialogue_owner='alice',dialogue_teacher=teacher,allow_dialogue_text=True) as app:
        h=app.semantic_fact('The Velmora light now hangs above the eastern stairwell.',action='propose',world=WORLD,interpret_text=True)
        assert h['status']=='HYPOTHESIS' and h['interpretation_verified'] is False
        a=app.semantic_fact('I adopt the exact proposal.',action='adopt',world=WORLD,proposal_id=h['record'])
        rec=app.semantic_fact('Where should the sailor look for the emergency light?',action='recall',world=WORLD,session='later',interpret_text=True)
        assert rec['record']==a['record'] and rec['statement']==A and not rec['verified']
        assert app.semantic_fact('unknown question',action='recall',world=WORLD,interpret_text=True)['status']=='UNKNOWN'
        with pytest.raises(ContractError):app.semantic_fact('Adopt.',action='adopt',world=WORLD,interpret_text=True)
    with Application(ROOT,journal_path=tmp_path/'journal.sqlite',dialogue_owner='alice') as app:
        with pytest.raises(ContractError):app.semantic_fact('Where?',action='recall',world=WORLD,interpret_text=True)
    assert len(calls)==3
