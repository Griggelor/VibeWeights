import json
import pytest
from vibeweights.application import Application
from vibeweights.bootstrap import BootstrapExpert,BootstrapSpec
from vibeweights.abi import ContractError
from test_semantic_dialogue_v08 import ROOT,A,B,WORLD,adopt

def test_current_context_only_cold_and_scope(tmp_path,monkeypatch):
    calls=[]
    def mock(self,payload):
        d=json.loads(payload);calls.append(d)
        assert set(d)=={'contract','question','instruction','current_statements'}
        raw=d['current_statements'][0] if d['current_statements'] else "I don't know."
        return dict(expert=self.spec.id,model=self.spec.model,origin='PRETRAINED',transport='LOCAL_TEXT',verified=False,proposal=raw)
    monkeypatch.setattr(BootstrapExpert,'propose',mock)
    teacher=BootstrapExpert(BootstrapSpec('fixture','not-real-model'))
    path=tmp_path/'journal.sqlite'
    def open_app():return Application(ROOT,journal_path=path,dialogue_owner='alice',dialogue_teacher=teacher,allow_dialogue_text=True)
    q='Where in Velmora should a sailor look for the emergency light?'
    with open_app() as app:
        h=app.semantic_fact('The emergency lantern at Velmora harbor hangs above the eastern stairwell.',
                           world=WORLD,action='propose',fact=A,identity_anchor='Velmora')
        a=adopt(app,h)
        with pytest.raises(ContractError):app.semantic_contextual_readout(q,world=WORLD)
        p=app.semantic_fact('Correction in Velmora: the lamp is now inside the western boathouse.',
                           world=WORLD,action='propose',fact=B,expected=a['record'])
        b=adopt(app,p,expected=a['record'])
    with open_app() as app:
        r=app.semantic_contextual_readout(q,world=WORLD,session='new-conversation',permit_fact_context=True)
        assert r['context_records']==[b['record']] and B['value'] in r['native_proposal']
        assert r['status']=='UNVERIFIED_PROPOSAL' and not r['verified'] and not r['parametric_learning']
        for question,world,mode in ((q,WORLD,'empty'),('Where is the light in Velmor?',WORLD,'named'),(q,'different','named')):
            out=app.semantic_contextual_readout(question,world=world,context_mode=mode,permit_fact_context=True)
            assert out['context_records']==[] and out['native_proposal']=="I don't know."
    assert len(calls)==4
    assert A['value'] not in json.dumps(calls)
    assert B['value'] in json.dumps(calls[0])
    assert all(not x['current_statements'] for x in calls[1:])
