import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.graph_wsp_serial import ActivationSlot

def test_activation_slot_scope_identity_and_single_use():
    scope="1"*64;p="2"*64;c="3"*64
    with pytest.raises(ContractError):ActivationSlot(scope=scope,producer=p,consumer=c,n=3,limit=11)
    slot=ActivationSlot(scope=scope,producer=p,consumer=c,n=3,limit=12)
    state=torch.tensor([1.,0.,1.])
    with pytest.raises(ContractError):slot.consume(consumer=c,scope=scope)
    with pytest.raises(ContractError):slot.publish(state,producer=c,scope=scope)
    slot.publish(state,producer=p,scope=scope);state.zero_()
    with pytest.raises(ContractError):slot.publish(state,producer=p,scope=scope)
    with pytest.raises(ContractError):slot.consume(consumer=c,scope=p)
    assert slot.consume(consumer=c,scope=scope).tolist()==[1.,0.,1.]
    assert slot.receipt()["bytes"]==12 and slot.receipt()["revision"]==1
    with pytest.raises(ContractError):slot.consume(consumer=c,scope=scope)
