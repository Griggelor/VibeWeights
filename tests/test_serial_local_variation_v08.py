import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.serial_local_variation import _observe,_stage_tensor_set,plan_variation
from vibeweights.coalition import Cooperation


def test_unsupported_or_unverified_receipts_do_not_trigger_requests():
    r={"payload":[98,1],"verified":False,"serial_causal":{"attempts":[]}}
    assert _observe([(r,"pin")],"g")==[]


def test_existing_mutation_operator_independent_complete_tensor_control():
    parent={"w":torch.tensor([1.,2.,3.]),"b":torch.zeros(2)}
    shapes={k:tuple(v.shape) for k,v in parent.items()}
    copy,metrics=_stage_tensor_set(parent,shapes,1,0.,1.)
    changed,m=_stage_tensor_set(parent,shapes,1,.05,1.)
    assert all(torch.equal(copy[k],v) and copy[k].data_ptr()!=v.data_ptr() for k,v in parent.items())
    assert all(not torch.equal(changed[k],v) and abs(m[k]["relative_delta"]-.05)<1e-6 for k,v in parent.items())
    with pytest.raises(ContractError,match="coverage"):_stage_tensor_set(parent,{"w":(3,)},1,.05,1.)


def test_invalid_birth_cap_refused_before_journal_read():
    h=Cooperation()
    try:
        with pytest.raises(ContractError,match="host birth bound"):
            plan_variation(h,"s","a"*64,authorization_sha256="b"*64,seed=1,max_births=2)
    finally:h.close()
