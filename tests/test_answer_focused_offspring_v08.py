import torch
import pytest
from vibeweights.abi import ContractError
from vibeweights.application import Application
from vibeweights.semantic_learning_material import MaterialGrant
from vibeweights.answer_focused_material import compile_answers,validate_answers
from vibeweights.native_aligned_offspring import basis,fit,STEPS,CAP
from vibeweights.native_target_tail_replay import TargetTailReplay
from vibeweights.native_full_material import state_sha
from test_native_last_projection_replay_v08 import Model
from test_semantic_dialogue_v08 import ROOT

def test_answer_material_only_current_revision(tmp_path):
    p=tmp_path/'journal.sqlite';world='fictional-524'
    f=dict(subject='The eastward field in fictional-524',relation='acts on',value='matte capsules only')
    with Application(ROOT,journal_path=p,dialogue_owner='alice') as app:
        h=app.semantic_fact('In '+world+', '+f['subject']+' '+f['relation']+' '+f['value']+'.',
                            world=world,action='propose',fact=f)
        a=app.semantic_fact('Adopt the exact fictional statement.',world=world,action='adopt',proposal_id=h['record'],expected=None)
        g=MaterialGrant('grant-524','alice',world,(a['record'],),'a'*64,STEPS)
        b=app.semantic_learning_material(g,permit_private_export=True)
        c=compile_answers(app.dialogue_mode,g,b,permit_private_export=True)
        assert len(c['payload']['rows'])==3 and all(x['target']=='Matte capsules only.' for x in c['payload']['rows'])
        assert all(f['value'] not in x['prompt'] for x in c['payload']['rows'])
        assert validate_answers(app.dialogue_mode,g,b,c,permit_private_export=True)==c['sha256']
        app.semantic_fact('Withdraw.',world=world,action='withdraw',query={k:f[k] for k in ('subject','relation')},expected=a['record'])
        with pytest.raises(ContractError):validate_answers(app.dialogue_mode,g,b,c,permit_private_export=True)

def test_actual_activation_basis_and_bounded_candidate():
    torch.manual_seed(524);m=Model().eval().requires_grad_(False)
    before=state_sha(m)
    e=[dict(input_ids=torch.tensor([[1,2,3,4,5,6]]),target_ids=torch.tensor([5,6,7,8,9]))]
    c=TargetTailReplay(m,e)
    a=basis(c,'aligned');r=basis(c,'random')
    assert a.shape==r.shape and not torch.equal(a,r)
    assert torch.allclose(a@a.T,torch.eye(4)/4,atol=1e-5,rtol=0)
    with pytest.raises(ContractError):fit(c,'aligned')
    for kind in ('random','aligned'):
        w,receipt=fit(c,kind,permit_approximate_research=True)
        assert state_sha(m)==before and not receipt['admission']
        if w is not None:
            assert receipt['steps']==STEPS and 0<receipt['realized_relative_change']<=CAP
            assert w.data_ptr()!=c.module.weight.data_ptr()
        else:assert receipt['status']=='PROBE_REFUSED'
