import pytest
from vibeweights.application import Application
from vibeweights.abi import ContractError
from test_semantic_dialogue_v08 import ROOT

WORLD='fictional-field'
SLOT='field-law'
A='The field acts throughout the chamber.'
B='The field acts only inside the marked region.'
CONDITIONS='Vacuum, no ordinary gravity or additional forces.'
def act(app,action,data=None,world=WORLD):
    return app.world_belief('Host records '+action+'.',world=world,slot=SLOT,action=action,
                            data=data or {},permit_world_action=True)
def predict(app,r,scenario,expected):
    return act(app,'predict',dict(target=r,scenario=scenario,expectation=expected))['record']
def observe(app,p,group,text):
    return act(app,'observe',dict(prediction=p,source_group=group,observation=text))['record']
def review(app,o,verdict):
    return act(app,'assess',dict(observation=o,verdict=verdict,rationale='Host reference assessment of the registered expectation.',reviewer='fixture-reviewer'))
def test_revision_requires_discriminating_evidence_and_cold_persistence(tmp_path):
    path=tmp_path/'journal.sqlite'
    def open_app():return Application(ROOT,journal_path=path,dialogue_owner='alice')
    with open_app() as app:
        initial=act(app,'init',dict(rule=A,conditions=CONDITIONS))
        old=initial['current_model']
        assert initial['model_status']=='HYPOTHESIS' and not initial['empirically_verified']
        p=predict(app,old,'Release a bead outside the region.','It accelerates downward.')
        o=observe(app,p,'uncertain-report','An unsupported claim says the bead stays still.')
        inconclusive=review(app,o,'inconclusive')
        assert inconclusive['current_model']==old
        with pytest.raises(ContractError):review(app,o,'conflict')
        with pytest.raises(ContractError):act(app,'candidate',dict(expected=old,rule=B,conditions=CONDITIONS))
        p2=predict(app,old,'Release an unsupported stationary bead outside the region.','It accelerates downward.')
        o2=observe(app,p2,'experiment-one','It remains stationary with the field on.')
        conflict=review(app,o2,'conflict')
        c=conflict['current_model']
        assert conflict['model_status']=='CONFLICTED' and conflict['rule']==A
        with pytest.raises(ContractError):predict(app,old,'same scenario','Accelerates.')
        candidate=act(app,'candidate',dict(expected=c,rule=B,conditions=CONDITIONS))['record']
        assert act(app,'read')['model_status']=='CONFLICTED'
        p3=predict(app,candidate,'A falling bead crosses the boundary.','Outside the region it continues at constant speed.')
        o3=observe(app,p3,'experiment-one','Speed stays constant.')
        same=review(app,o3,'support')['record']
        with pytest.raises(ContractError):act(app,'revise',dict(expected=c,candidate=candidate,support=same))
        o4=observe(app,p3,'experiment-two','Independent boundary test: speed remains constant.')
        support=review(app,o4,'support')['record']
    with open_app() as app:
        assert act(app,'read')['current_model']==c
        result=act(app,'revise',dict(expected=c,candidate=candidate,support=support))
        assert result['rule']==B and result['model_status']=='HYPOTHESIS' and not result['empirically_verified']
        with pytest.raises(ContractError):act(app,'revise',dict(expected=c,candidate=candidate,support=support))
        assert act(app,'read',world='other-world')['model_status']=='UNKNOWN'
        assert app.dialogue_mode.ledger.read(old,app.dialogue_mode.access).status=='HYPOTHESIS'
        assert app.dialogue_mode.ledger.read(c,app.dialogue_mode.access).status=='CONFLICTED'
    with open_app() as app:
        assert act(app,'read')['rule']==B
        assert act(app,'read')['current_model']==result['current_model']
def test_private_permission_and_stale_observation(tmp_path):
    with Application(ROOT,journal_path=tmp_path/'journal.sqlite',dialogue_owner='alice') as app:
        with pytest.raises(ContractError):app.world_belief('No authority.',world=WORLD,slot=SLOT,action='read',data={})
        a=act(app,'init',dict(rule=A,conditions=CONDITIONS))
        p=predict(app,a['record'],'A bead outside.','Accelerates.')
        with pytest.raises(ContractError):act(app,'observe',dict(prediction=p,observation='Still.',source_group='test'),world='other-world')
        o=observe(app,p,'test','Still.')
        with pytest.raises(ContractError):observe(app,p,'test','Other.')
        review(app,o,'conflict')
        with pytest.raises(ContractError):observe(app,p,'another','Still.')
