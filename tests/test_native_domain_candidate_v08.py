import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.native_unknown_renderer import NativeDomainGate,NativeUnknownRenderer
from vibeweights.native_domain_candidate import bind_domain_candidate

def test_independent_gate_binding():
    g=NativeDomainGate(8,width=4).eval().requires_grad_(False)
    p=NativeUnknownRenderer(g)
    with torch.no_grad():p.unknown_value.normal_()
    p.eval().requires_grad_(False)
    q=NativeDomainGate(8,width=4).eval().requires_grad_(False)
    q.calibrate(-2.)
    c=bind_domain_candidate(p,q)
    assert torch.equal(c.unknown_value,p.unknown_value)
    assert c.unknown_value.data_ptr()!=p.unknown_value.data_ptr()
    assert c.gate is not q and not c.training
    x=torch.randn(1,5,8)
    assert torch.equal(c.gate(x),q(x))
    q.calibrate(2.)
    assert float(c.gate.threshold)==-2. and float(p.gate.threshold)==0.
    assert not any(v.requires_grad for v in c.parameters())
    with pytest.raises(ContractError):bind_domain_candidate(p,q.train())
    with pytest.raises(ContractError):bind_domain_candidate(p,NativeDomainGate(9).eval().requires_grad_(False))
