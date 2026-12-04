import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.continual_graph_experiment import PLAN,HELD_PLAN,boundary,draw_second,audit_second
from vibeweights.graph_continual_competence import SHAPES,WEIGHT_BYTES,retained_sha
from vibeweights.graph_acquired_competence import ALL_SHAPES,BYTES


def test_second_fresh_boundary_and_budget():
    assert boundary(9)=={5,6} and boundary(12)=={7,8}
    assert sum(2*g for s,n,g in PLAN if s=="practice")==48
    assert sum(2*g for s,n,g in HELD_PLAN)==144
    assert {n for s,n,g in PLAN if s=="practice"}.isdisjoint({n for s,n,g in PLAN if s=="size_ood"})
    plan=(("practice",8,1),);rows=draw_second((),seed=165101,plan=plan)
    audit_second(rows,(),plan)
    with pytest.raises(ContractError):audit_second(rows,{rows[0]["structure"]},plan)


def test_second_readout_independent_retained_tensor_pin():
    t={k:torch.zeros(v) for k,v in SHAPES.items()}
    old=retained_sha(t);t["second.w"].fill_(1)
    assert retained_sha(t)==old
    t["majority.w"].fill_(1)
    assert retained_sha(t)!=old and WEIGHT_BYTES==BYTES+12
    assert set(SHAPES)-set(ALL_SHAPES)=={"second.w","second.b"}
