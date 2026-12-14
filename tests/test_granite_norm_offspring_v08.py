import sys
from pathlib import Path
import torch
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_granite_norm_offspring as m
from vibeweights.native_norm_offspring import learn_norm,STEPS,CAP
from vibeweights.native_full_material import state_sha
from test_native_last_projection_replay_v08 import Model

def test_actual_native_single_tensor_update():
    torch.manual_seed(520);parent=Model().eval().requires_grad_(False)
    import copy
    child=copy.deepcopy(parent);before=state_sha(parent)
    e=[dict(input_ids=torch.tensor([[1,2,3,4]]),target_ids=torch.tensor([5,6]))]
    fit=learn_norm(child,e)
    assert fit['steps']==STEPS and fit['changed_tensor_count']==1
    assert 0<fit['trajectory'][-1]['realized_relative_change']<=CAP
    assert state_sha(parent)==before and state_sha(child)!=before

def test_actual_dialogue_current_revision_and_matched_questions(tmp_path):
    for w in 'ab':
        p=tmp_path/(w+'.sqlite');g,b,old=m.make_material(p,w,'a'*64)
        assert b['payload']['lessons'][0]['target_sentence']==m.statement(m.VALUES[w])
        assert old!=g.revisions[0];m.revalidate(p,g,b)
    for row in m.cohort():
        assert all(m.VALUES[w] not in str(m.messages(row)) for w in 'ab')
        if row['kind']=='rule':assert m.statement(m.VALUES['a']) in str(m.messages(row,'a'))
