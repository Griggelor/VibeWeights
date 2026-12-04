import pytest
from vibeweights.abi import ContractError
from vibeweights.managed_serial_application import _weight_cap,_cases
from vibeweights.reachability_protocol import encode


def test_serial_managed_caps_and_qualification_distinctness():
    assert _weight_cap(0)==0
    with pytest.raises(ContractError):_weight_cap(True)
    p=[21,*encode(3,[(0,1),(1,2)],0,2)]
    with pytest.raises(ContractError):_cases([p]*32)
    with pytest.raises(ContractError):_cases([[]]*32)
