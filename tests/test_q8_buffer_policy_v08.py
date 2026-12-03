"""V1 receipt-compatible normalization and explicit V2 provider contract."""
from types import SimpleNamespace
import pytest
from vibeweights.abi import ContractError
from vibeweights.native_buffer_budget import (NAMES,NAMES_V2,POLICY,POLICY_V2,Q8_WORKSPACE,
    normalize,plan,check,exact_test_budget)

def test_versioned_q8_buffer_policy():
    def provider(bounds):
        return SimpleNamespace(named_buffer_requirements=lambda payload:{"device":"cpu","boundaries":bounds})
    p=SimpleNamespace(cores={"fp":provider([[NAMES[0],6]]),"q":provider([[NAMES[0],6],[Q8_WORKSPACE,1024]])})
    v1={"contract":POLICY,"devices":{"cpu":{k:6 if k==NAMES[0] else 0 for k in NAMES}}}
    assert normalize(v1)==v1
    assert exact_test_budget(p,[],["fp"])==v1
    assert check(p,[],["fp"],v1)["contract"]==POLICY
    with pytest.raises(ContractError,match="requires native-buffer-budget-v2"):check(p,[],["fp","q"],v1)
    v2=exact_test_budget(p,[],["fp","q"])
    assert v2["contract"]==POLICY_V2 and set(v2["devices"]["cpu"])==set(NAMES_V2)
    assert v2["devices"]["cpu"][Q8_WORKSPACE]==1024
    assert check(p,[],["fp","q"],v2)["rows"]["q"]["boundaries"]==[[NAMES[0],6],[Q8_WORKSPACE,1024]]
    assert check(p,[],["fp"],v2)["max_per_named_buffer"]["cpu"][Q8_WORKSPACE]==0
    with pytest.raises(ContractError,match="device caps"):normalize({"contract":POLICY_V2,"devices":v1["devices"]})
    with pytest.raises(ContractError,match="workspace budget exceeded"):check(p,[],["fp","q"],
        {"contract":POLICY_V2,"devices":{"cpu":{**v2["devices"]["cpu"],Q8_WORKSPACE:1023}}})
