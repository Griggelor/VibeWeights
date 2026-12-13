import pytest
from vibeweights.application import Application
from vibeweights.abi import ContractError
from test_world_belief_v08 import ROOT,act,predict,observe,review,A,B,CONDITIONS,WORLD

def setup(app):
    base=act(app,'init',dict(rule=A,conditions=CONDITIONS))['record']
    p=predict(app,base,'Outside release.','Downward acceleration.')
    o=observe(app,p,'initial-experiment','The bead remains stationary.')
    conflict=review(app,o,'conflict')['current_model']
    c1=act(app,'candidate',dict(expected=conflict,rule=B,conditions=CONDITIONS))['record']
    c2=act(app,'candidate',dict(expected=conflict,rule='The field acts nowhere.',conditions=CONDITIONS))['record']
    return conflict,c1,c2
def start(app,conflict,c1,c2,scenario):
    p1=predict(app,c1,scenario,'Prediction from candidate one.')
    p2=predict(app,c2,scenario,'Prediction from candidate two.')
    c=act(app,'contest-open',dict(expected=conflict,predictions=[p1,p2]))
    assert c['comparison_status']=='PREDICTIONS_REGISTERED'
    return c['record']
def end(app,c,c1,c2,group,v1,v2):
    o=act(app,'contest-observe',dict(contest=c,observation='Common test outcome.',source_group=group))
    a=act(app,'contest-assess',dict(contest=c,observation=o['record'],reviewer='fixture-reviewer',
            verdicts=[dict(target=c1,verdict=v1,rationale='Host test judgment.'),
                      dict(target=c2,verdict=v2,rationale='Host test judgment.')]))
    assert a['comparison_status']=='ASSESSED'
    return a['record']
def test_matched_comparison_and_cold_revision(tmp_path):
    path=tmp_path/'journal.sqlite'
    def app():return Application(ROOT,journal_path=path,dialogue_owner='alice')
    with app() as a:
        conflict,c1,c2=setup(a)
        p=predict(a,c1,'One scenario.','A.')
        q=predict(a,c2,'Different scenario.','B.')
        with pytest.raises(ContractError):act(a,'contest-open',dict(expected=conflict,predictions=[p,q]))
        c=start(a,conflict,c1,c2,'Release an inside bead.')
        assert act(a,'contest-select',dict(expected=conflict))['comparison_status']=='UNRESOLVED'
        with pytest.raises(ContractError):act(a,'candidate',dict(expected=conflict,rule='Another',conditions=CONDITIONS))
        with pytest.raises(ContractError):act(a,'contest-observe',dict(contest=c,observation='Outcome',source_group='initial-experiment'))
        with pytest.raises(ContractError):act(a,'contest-assess',dict(contest=c,observation=1,verdicts=[],reviewer='host'))
        s1=end(a,c,c1,c2,'experiment-two','support','conflict')
        c=start(a,conflict,c1,c2,'Cross the boundary while moving.')
        with pytest.raises(ContractError):act(a,'contest-observe',dict(contest=c,observation='Same source',source_group='experiment-two'))
        assert act(a,'contest-select',dict(expected=conflict))['comparison_status']=='UNRESOLVED'
        s2=end(a,c,c1,c2,'experiment-three','support','support')
        with pytest.raises(ContractError):act(a,'revise',dict(expected=conflict,candidate=c1,support=s1))
    with app() as a:
        assert act(a,'read')['model_status']=='CONFLICTED'
        selected=act(a,'contest-select',dict(expected=conflict))
        assert selected['comparison_winner']==c1 and selected['comparison_status']=='REVISED_HYPOTHESIS'
        assert selected['rule']==B and selected['model_status']=='HYPOTHESIS'
        assert selected['empirically_verified'] is False
        rec=a.dialogue_mode.ledger.read(selected['record'],a.dialogue_mode.access)
        assert s1 in rec.parents and s2 in rec.parents
        with pytest.raises(ContractError):act(a,'contest-select',dict(expected=conflict))
    with app() as a:assert act(a,'read')['current_model']==selected['current_model']
def test_no_cherry_picking_or_forced_consensus(tmp_path):
    with Application(ROOT,journal_path=tmp_path/'journal.sqlite',dialogue_owner='alice') as a:
        conflict,c1,c2=setup(a)
        c=start(a,conflict,c1,c2,'First distinct scenario.')
        end(a,c,c1,c2,'group-one','support','support')
        c=start(a,conflict,c1,c2,'Second distinct scenario.')
        end(a,c,c1,c2,'group-two','support','support')
        assert act(a,'contest-select',dict(expected=conflict))['comparison_status']=='UNRESOLVED'
        c=start(a,conflict,c1,c2,'Third distinct scenario.')
        end(a,c,c1,c2,'group-three','conflict','conflict')
        assert act(a,'contest-select',dict(expected=conflict))['comparison_status']=='UNRESOLVED'
        assert act(a,'read')['model_status']=='CONFLICTED'
def test_no_favorable_subset_of_legacy_assessments(tmp_path):
    with Application(ROOT,journal_path=tmp_path/'journal.sqlite',dialogue_owner='alice') as a:
        conflict,c1,c2=setup(a)
        p=predict(a,c1,'Adverse scenario.','Unexpected outcome.')
        o=observe(a,p,'adverse-source','Contradiction.')
        review(a,o,'conflict')
        p=predict(a,c1,'Favorable scenario.','Expected outcome.')
        o=observe(a,p,'favorable-source','Matches.')
        s=review(a,o,'support')['record']
        with pytest.raises(ContractError,match='adverse'):act(a,'revise',dict(expected=conflict,candidate=c1,support=s))
        c=start(a,conflict,c1,c2,'First matched scenario.')
        end(a,c,c1,c2,'group-one','support','conflict')
        c=start(a,conflict,c1,c2,'Second matched scenario.')
        end(a,c,c1,c2,'group-two','support','conflict')
        assert act(a,'contest-select',dict(expected=conflict))['comparison_status']=='UNRESOLVED'
