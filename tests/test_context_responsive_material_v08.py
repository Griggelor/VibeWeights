import copy
import pytest
from vibeweights.abi import ContractError
from vibeweights.application import Application
from vibeweights.semantic_learning_material import MaterialGrant
from vibeweights.context_responsive_material import compile_context,validate_context
from vibeweights.dialogue_learning import pin
from test_semantic_dialogue_v08 import ROOT

@pytest.mark.parametrize('pattern',['ribbed','dotted'])
def test_private_context_curricula_preserve_revision_and_conditional_scope(tmp_path,pattern):
    world='fictional-591';other='fictional-other-591'
    f=dict(subject='The eastward field of '+world,relation='acts on',value=pattern+' capsules only')
    with Application(ROOT,journal_path=tmp_path/'journal.sqlite',dialogue_owner='alice') as app:
        h=app.semantic_fact(f['subject']+' acts on '+f['value']+'.',world=world,action='propose',fact=f)
        a=app.semantic_fact('Adopt this fictional assumption.',world=world,action='adopt',proposal_id=h['record'],expected=None)
        g=MaterialGrant('grant-591','alice',world,(a['record'],),'a'*64,16)
        b=app.semantic_learning_material(g,permit_private_export=True)
        kw=dict(training_other=other,permit_private_export=True)
        c=compile_context(app.dialogue_mode,g,b,**kw);p=c['payload'];arms=p['curricula']
        assert len(arms['recall-only'])==len(arms['context-contrast'])==9
        assert arms['recall-only'][:3]==arms['context-contrast'][:3]
        assert all(x['kind']=='recall' and x['target']==pattern.capitalize()+' capsules only.' for x in arms['recall-only'])
        for scope in (world,other):
            rows=[x for x in arms['context-contrast'] if x['kind']=='conditional' and x['scope']==scope]
            assert {x['target'] for x in rows}=={'Ribbed capsules only.','Dotted capsules only.'}
            assert all(x['conditional_premise']['status']=='CONDITIONAL_EXERCISE_ONLY' for x in rows)
        assert not p['conditional_exercises_are_adopted_facts'] and not p['training_authorized']
        assert validate_context(app.dialogue_mode,g,b,c,**kw)==c['sha256']
        bad=copy.deepcopy(c);bad['payload']['curricula']['context-contrast'][-1]['target']='Ribbed capsules only.'
        bad['sha256']=pin(bad['payload'])
        with pytest.raises(ContractError,match='current contextual curriculum changed'):
            validate_context(app.dialogue_mode,g,b,bad,**kw)
        app.semantic_fact('Withdraw.',world=world,action='withdraw',query={k:f[k] for k in ('subject','relation')},expected=a['record'])
        with pytest.raises(ContractError):validate_context(app.dialogue_mode,g,b,c,**kw)
