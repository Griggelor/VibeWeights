"""Bounded four-owner serial protocol retains actual pair evidence."""
from itertools import combinations
import pytest
from vibeweights.abi import ContractError
from vibeweights.social_serial import subsets,FOUR_POLICY,verify_history
from vibeweights.social_serial_context import limits
from vibeweights.social_revisions import additive,_decode
from vibeweights.qwen3_fragments import _hash
import json


def test_four_complete_powerset_and_legacy_order():
    owners=["z","g","a","b"]
    want=tuple(g for n in range(5) for g in combinations(sorted(owners),n))
    assert subsets(owners,limit=4)==want and len(want)==16
    assert len([g for g in want if len(g)==2])==6
    assert subsets(owners[:3],limit=3)==subsets(owners[:3],limit=4)
    with pytest.raises(ContractError):subsets(owners,limit=3)
    with pytest.raises(ContractError):subsets(["a","a"],limit=4)
    assert limits([98,1]).requests==2 and limits([98,1]).events==5
    assert limits([98,1],receivers=3).requests==3 and limits([98,1],receivers=3).events==6


def test_four_population_contract_not_generic_growth():
    spec={"contract":"social-episodes-v1","width":32,"output_width":1,"credit_policy":FOUR_POLICY,
          "cores":{k:str(i)*64 for i,k in enumerate(("a","b","g","z"))}}
    assert _decode(json.dumps(spec),_hash(spec))==spec
    three={**spec,"cores":{k:v for k,v in spec["cores"].items() if k!="b"}}
    with pytest.raises(ContractError):_decode(json.dumps(three),_hash(three))
    assert not additive(three,spec)
    assert not additive(spec,{**spec,"cores":{**spec["cores"],"c":"4"*64}})


def test_four_history_requires_exact_population_and_complete_subsets():
    spec={"credit_policy":FOUR_POLICY,"cores":{"a":"a"*64,"b":"b"*64,"g":"c"*64,"z":"d"*64}}
    r={"members":["a","g"],"serial_causal":{"contract":FOUR_POLICY,"attempts":[]}}
    with pytest.raises(ContractError,match="historical population"):
        verify_history(None,r,FOUR_POLICY)
    with pytest.raises(ContractError,match="complete interventions"):
        verify_history(None,r,FOUR_POLICY,population_spec=spec)
