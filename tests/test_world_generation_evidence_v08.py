import copy
import pytest
from vibeweights.application import Application
from vibeweights.abi import ContractError
from vibeweights.dialogue_learning import pin
from vibeweights.world_learning_material import WorldMaterialGrant
from vibeweights.world_generation_evidence import validate,CONTRACT
from test_world_belief_v08 import ROOT,act,predict,observe,review,WORLD,SLOT
from test_world_competition_v08 import start,end
from test_world_hypothesis_generations_v08 import unresolved,reopen,new_candidates,review_history

def test_full_generation_evidence_is_private_exact_and_stale_safe(tmp_path):
    p=tmp_path/'journal.sqlite'
    def open_app():return Application(ROOT,journal_path=p,dialogue_owner='alice')
    with open_app() as app:
        old,c1,c2,obs=unresolved(app)
        q=predict(app,c1,'Standalone historical test.','Moves.')
        adverse=observe(app,q,'standalone-adverse','Does not move.')
        assessment=review(app,adverse,'conflict')['record']
        root=reopen(app,old)['current_model'];a,b=new_candidates(app,root)
        historical=review_history(app,root,[a,b],obs+[adverse])['record']
        for i in range(2):
            c=start(app,root,a,b,'Fresh scenario '+str(i))
            end(app,c,a,b,'fresh-'+str(i),'support','conflict')
        result=act(app,'contest-select',dict(expected=root))
        g=WorldMaterialGrant('grant-world-generations','alice',WORLD,SLOT,result['current_model'],'a'*64)
        with pytest.raises(ContractError):app.world_generation_evidence(g)
        bundle=app.world_generation_evidence(g,permit_private_export=True)
        payload=bundle['payload']
        assert payload['contract']==CONTRACT and payload['generation']==1
        assert payload['historical_annotations_are_not_new_experiments']
        assert len(payload['historical_comparisons'])==len(payload['prospective_comparisons'])==2
        assert len(payload['historical_observations'])==4
        assert payload['retrospective_assessment']['record']==historical
        assert not any(payload[k] for k in ('training_authorized','empirically_verified','admission','global_sharing'))
        ids={v['record']['id'] for v in payload['records']}
        assert {old,c1,c2,root,a,b,adverse,assessment,historical,result['current_model']}<=ids
        for v in payload['records']:
            assert v['record_sha256']==pin(v['record']) and v['metadata_sha256']==pin(v['metadata'])
            assert set(v['record']['parents'])<=ids
        with pytest.raises(ContractError):app.world_learning_material(g,permit_private_export=True)
    with open_app() as app:
        assert validate(app.dialogue_mode,g,bundle,permit_private_export=True)==bundle['sha256']
        bad=copy.deepcopy(bundle);bad['payload']['records'].pop();bad['sha256']=pin(bad['payload'])
        with pytest.raises(ContractError):validate(app.dialogue_mode,g,bad,permit_private_export=True)
        q=predict(app,result['current_model'],'Later test.','Moves.')
        o=observe(app,q,'later-source','Contradiction.')
        review(app,o,'conflict')
        with pytest.raises(ContractError):app.world_generation_evidence(g,permit_private_export=True)
