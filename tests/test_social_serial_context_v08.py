import pytest
from vibeweights.abi import ContractError
from vibeweights.social_serial_context import activation_targets,native_payload,impulse,limits
from vibeweights.reachability_protocol import encode


def test_context_pair_evidence_separate_from_indispensability():
    assert activation_targets(("a","g","z"),{"g":{"a":1.,"z":-1.}})=={"a":1.,"g":1.,"z":-1.}
    assert activation_targets(("a","g","z"),{"g":{"a":1.,"z":1.}})=={"a":1.,"g":1.,"z":1.}
    assert activation_targets(("a","g","z"),{})=={"a":0.,"g":0.,"z":0.}
    with pytest.raises(ContractError):activation_targets(("g",),{"g":{"x":1.}})


def test_same_native_payload_independent_perceptual_context():
    raw=encode(3,[(0,1),(1,2)],0,2)
    a=[21,*raw];b=[22,*raw];c=[98,1]
    assert native_payload(a)==native_payload(b)==raw
    assert native_payload(c) is None and limits(c).published_bytes==4
    assert all(sum(impulse(p,"histogram"))==1 for p in (a,b,c))
    assert len({tuple(impulse(p,"histogram")) for p in (a,b,c)})==3
    with pytest.raises(ContractError):native_payload([21,1])
