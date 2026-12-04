import pytest
from vibeweights.abi import ContractError
from vibeweights.social_serial import subsets,credit,MIXED_POLICY
from vibeweights.social_serial_mixed import limits,validate_payload
from vibeweights.fragment_multiport import pack_ports


def test_mixed_actual_subsets_and_empty_transport():
    assert subsets(["g","p","w"],limit=3)==((),("g",),("p",),("w",),("g","p"),("g","w"),("p","w"),("g","p","w"))
    with pytest.raises(ContractError):subsets(["g","p","w"])
    p=pack_ports([[99],[1,0,1],[98]])
    assert validate_payload(p)==((99,),(1,0,1),(98,))
    assert limits(p).events==1
    with pytest.raises(ContractError):validate_payload(pack_ports([[14,99],[1],[99]]))


def test_mixed_population_revision_cannot_grow():
    import json
    from vibeweights.social_revisions import _decode,additive
    from vibeweights.qwen3_fragments import _hash
    s={"contract":"social-episodes-v1","width":32,"output_width":3,"credit_policy":MIXED_POLICY,
       "cores":{"g":"1"*64,"p":"2"*64,"w":"3"*64}}
    assert _decode(json.dumps(s),_hash(s))==s
    with pytest.raises(ContractError):_decode(json.dumps({**s,"output_width":1}),_hash({**s,"output_width":1}))
    assert not additive(s,{**s,"cores":{**s["cores"],"x":"4"*64}})
