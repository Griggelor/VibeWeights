import pytest
from vibeweights.application import Application
from vibeweights.abi import ContractError
from vibeweights.world_learning_material import WorldMaterialGrant
from test_world_belief_v08 import ROOT,act,predict,CONDITIONS,WORLD,SLOT
from test_world_competition_v08 import setup,start,end

def review_history(app,root,targets,observations,*,adverse=False):
    return act(app,'contest-history-assess',dict(expected=root,reviewer='fixture-reviewer',
       verdicts=[dict(observation=o,target=t,verdict='conflict' if adverse and t==targets[0] and i==0 else 'support',
                     rationale='Retrospective fixture assessment, not an experiment.')
                 for i,o in enumerate(observations) for t in targets]))

def unresolved(app):
    conflict,c1,c2=setup(app)
    from vibeweights.dialogue_learning import DialogueLearning
    from vibeweights.world_belief import NAMESPACE
    d=DialogueLearning(app.dialogue_mode.ledger,app.dialogue_mode.access,scope=app.dialogue_mode.scope,session=NAMESPACE)
    _,m=d.object(conflict);_,a=d.object(m['conflict'])
    obs=[a['observation']]
    for i in range(2):
        c=start(app,conflict,c1,c2,'Previous scenario '+str(i))
        aid=end(app,c,c1,c2,'previous-'+str(i),'support','support')
        _,am=d.object(aid);obs.append(am['observation'])
    return conflict,c1,c2,obs

def reopen(app,root):
    return act(app,'contest-reopen',dict(expected=root,rationale='Both alternatives remain indistinguishable.'))

def new_candidates(app,root):
    return [act(app,'candidate',dict(expected=root,rule=v,conditions=CONDITIONS))['record']
            for v in ('The field acts on dark beads only.','The field acts on pale beads only.')]

def test_reopen_preserves_history_requires_fresh_matched_evidence(tmp_path):
    p=tmp_path/'journal.sqlite'
    def open_app():return Application(ROOT,journal_path=p,dialogue_owner='alice')
    with open_app() as app:
        old,c1,c2,obs=unresolved(app)
        new=reopen(app,old)
        root=new['current_model']
        assert new['comparison_status']=='REOPENED' and new['comparison_generation']==1
        assert new['historical_comparison_rounds']==2 and new['model_status']=='CONFLICTED'
        assert root!=old and not new['empirically_verified']
        with pytest.raises(ContractError):predict(app,c1,'New','Prediction.')
        with pytest.raises(ContractError):reopen(app,old)
        with pytest.raises(ContractError):act(app,'candidate',dict(expected=root,rule='The field acts nowhere.',conditions=CONDITIONS))
        a,b=new_candidates(app,root)
        with pytest.raises(ContractError):start(app,root,a,b,'Fresh scenario one.')
        with pytest.raises(ContractError):review_history(app,root,[a,b],obs[:-1])
        assert review_history(app,root,[a,b],obs)['comparison_status']=='HISTORY_ASSESSED'
        with pytest.raises(ContractError):act(app,'candidate',dict(expected=root,rule='Another',conditions=CONDITIONS))
        with pytest.raises(ContractError):start(app,root,a,b,'Previous scenario 0')
        c=start(app,root,a,b,'Fresh scenario one.')
        with pytest.raises(ContractError):act(app,'contest-observe',dict(contest=c,observation='Reuse',source_group='previous-0'))
        end(app,c,a,b,'fresh-one','support','conflict')
        with pytest.raises(ContractError):reopen(app,root)
        c=start(app,root,a,b,'Fresh scenario two.')
        end(app,c,a,b,'fresh-two','support','conflict')
        with pytest.raises(ContractError):reopen(app,root)
    with open_app() as app:
        result=act(app,'contest-select',dict(expected=root))
        assert result['comparison_status']=='REVISED_HYPOTHESIS' and result['comparison_winner']==a
        assert result['model_status']=='HYPOTHESIS' and not result['empirically_verified']
        g=WorldMaterialGrant('grant-test','alice',WORLD,SLOT,result['current_model'],'a'*64)
        with pytest.raises(ContractError,match='generation-aware'):app.world_learning_material(g,permit_private_export=True)
        assert app.dialogue_mode.ledger.read(old,app.dialogue_mode.access).status=='CONFLICTED'

def test_prior_evidence_cannot_be_ignored_and_generation_is_bounded(tmp_path):
    with Application(ROOT,journal_path=tmp_path/'journal.sqlite',dialogue_owner='alice') as app:
        old,_,_,obs=unresolved(app)
        root=reopen(app,old)['current_model'];a,b=new_candidates(app,root)
        review_history(app,root,[a,b],obs,adverse=True)
        from vibeweights.dialogue_learning import DialogueLearning
        from vibeweights.world_belief import NAMESPACE
        d=DialogueLearning(app.dialogue_mode.ledger,app.dialogue_mode.access,scope=app.dialogue_mode.scope,session=NAMESPACE)
        for i in range(2):
            c=start(app,root,a,b,'Generation one scenario '+str(i))
            aid=end(app,c,a,b,'new-'+str(i),'support','conflict')
            _,am=d.object(aid);obs.append(am['observation'])
        assert act(app,'contest-select',dict(expected=root))['comparison_status']=='UNRESOLVED'
        root2=reopen(app,root)['current_model']
        x,y=[act(app,'candidate',dict(expected=root2,rule=v,conditions=CONDITIONS))['record']
             for v in ('Field acts on round beads only.','Field acts on square beads only.')]
        review_history(app,root2,[x,y],obs)
        for i in range(2):
            c=start(app,root2,x,y,'Generation two scenario '+str(i))
            end(app,c,x,y,'last-'+str(i),'support','support')
        assert act(app,'contest-select',dict(expected=root2))['comparison_status']=='UNRESOLVED'
        with pytest.raises(ContractError,match='budget'):reopen(app,root2)


def test_standalone_adverse_observation_must_not_disappear(tmp_path):
    with Application(ROOT,journal_path=tmp_path/'journal.sqlite',dialogue_owner='alice') as app:
        old,c1,c2,obs=unresolved(app)
        from test_world_belief_v08 import observe,review
        p=predict(app,c1,'Standalone adverse scenario.','It moves.')
        adverse=observe(app,p,'standalone-adverse','It stays still.')
        review(app,adverse,'conflict')
        p=predict(app,c2,'Standalone unassessed scenario.','It moves.')
        unassessed=observe(app,p,'standalone-unassessed','It stays still.')
        root=reopen(app,old)['current_model'];a,b=new_candidates(app,root)
        with pytest.raises(ContractError):review_history(app,root,[a,b],obs)
        review_history(app,root,[a,b],obs+[adverse,unassessed])
        with pytest.raises(ContractError):start(app,root,a,b,'Standalone adverse scenario.')
        c=start(app,root,a,b,'New matched scenario.')
        with pytest.raises(ContractError):act(app,'contest-observe',dict(contest=c,observation='Reuse',source_group='standalone-unassessed'))
