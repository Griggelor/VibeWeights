from vibeweights.social_serial_context import activation_targets,impulse
from vibeweights.reachability_protocol import encode
from vibeweights.serial_mixed_prior_fixtures import draw_second
from vibeweights.abi import ContractError
import pytest


def test_empty_discovery_pair_positive_without_owner_supervision():
    assert activation_targets(("g","z"),{"g":{"z":1.}})=={"g":1.,"z":1.}
    assert activation_targets(("g",),{})=={"g":0.}
    assert activation_targets((),{})=={}
    assert activation_targets(("a","g"),{"g":{"a":0.}})=={"a":0.,"g":0.}


def test_parallel_prior_second_fixture_cap():
    rows=draw_second((),seed=169101,plan=(("structure_ood",9,2),),max_payload=48)
    assert len(rows)==4 and all(len(r["payload"])<=48 for r in rows)
    with pytest.raises(ContractError):draw_second((),seed=169101,plan=(),max_payload=True)
