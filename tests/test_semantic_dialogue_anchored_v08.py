import json
import pytest
from vibeweights.application import Application
from vibeweights.bootstrap import BootstrapExpert,BootstrapSpec
from vibeweights.abi import ContractError
from test_semantic_dialogue_v08 import ROOT,A,B,WORLD,adopt

def test_anchor_gate_and_relation_check(tmp_path,monkeypatch):
    calls=[]
    def mock(self,payload):
        d=json.loads(payload);calls.append(d)
        if d['mode']=='select':
            assert len(d['candidates'])==1 and A['value'] not in json.dumps(d['candidates'])
            raw=json.dumps({'record':d['candidates'][0]['record']})
        elif d['mode']=='verify-relation':
            assert A['value'] not in json.dumps(d['candidate'])
            raw='false' if 'roof' in d['question'] else 'true'
        elif d['mode']=='revision':
            raw=json.dumps({'value':B['value']})
        else:raise AssertionError(d)
        return dict(expert=self.spec.id,model=self.spec.model,origin='PRETRAINED',transport='LOCAL_TEXT',verified=False,proposal=raw)
    monkeypatch.setattr(BootstrapExpert,'propose',mock)
    teacher=BootstrapExpert(BootstrapSpec('fixture','not-real-model'))
    path=tmp_path/'j.sqlite'
    def open_app():return Application(ROOT,journal_path=path,dialogue_owner='alice',dialogue_teacher=teacher,allow_dialogue_text=True)
    def ask(app,text):return app.semantic_fact(text,world=WORLD,action='recall',interpret_text=True,guarded_match=True)
    with open_app() as app:
        h=app.semantic_fact('The emergency lantern at Velmora harbor hangs above the eastern stairwell.',world=WORLD,
                           action='propose',fact=A,identity_anchor='Velmora')
        a=adopt(app,h)
        assert ask(app,'Where is the emergency light in Velmor?')['status']=='UNKNOWN'
        assert len(calls)==0
        assert ask(app,'What material is the roof in Velmora?')['status']=='UNKNOWN'
        assert len(calls)==2
        q=ask(app,'Where should I look for the emergency light in Velmora?')
        assert q['record']==a['record'] and not q['verified']
        p=app.semantic_fact('Correction in Velmora: the lamp is now inside the western boathouse.',world=WORLD,
                           action='propose',expected=a['record'],interpret_text=True,revision_bound=True)
        b=adopt(app,p,expected=a['record'])
    with open_app() as app:
        assert ask(app,'Where should I look for the emergency light in Velmora?')['record']==b['record']
        assert ask(app,'Where is the light in Velmoran?')['status']=='UNKNOWN'
    assert len(calls)==7

def test_anchor_source_and_legacy_no_match(tmp_path,monkeypatch):
    def trap(*_):pytest.fail('no model should be called for absent anchor')
    monkeypatch.setattr(BootstrapExpert,'propose',trap)
    teacher=BootstrapExpert(BootstrapSpec('fixture','not-real-model'))
    with Application(ROOT,journal_path=tmp_path/'j.sqlite',dialogue_owner='alice',dialogue_teacher=teacher,allow_dialogue_text=True) as app:
        for anchor in ('Unknownville','Ve'):
            with pytest.raises(ContractError):app.semantic_fact('In Velmora the lamp hangs above the eastern stairwell.',world=WORLD,
                action='propose',fact=A,identity_anchor=anchor)
        p=app.semantic_fact('The lamp in Velmora hangs above the eastern stairwell.',world=WORLD,action='propose',fact=A)
        adopt(app,p)
        assert app.semantic_fact('Where is the Velmora lantern?',world=WORLD,action='recall',interpret_text=True,guarded_match=True)['status']=='UNKNOWN'
