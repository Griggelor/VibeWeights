import copy
import pytest
from vibeweights.abi import ContractError
from vibeweights.reachability_protocol import (generate,audit,encode,decode,bfs_oracle,closure_oracle,structural_signature,model_input)

def test_reachability_oracles_and_invariance():
    e=[(0,1),(1,2),(2,0),(2,3)]
    p=encode(5,e,0,3);q=encode(5,e,0,4)
    assert bfs_oracle(p)==closure_oracle(p)==1
    assert bfs_oracle(q)==closure_oracle(q)==0
    relabel=[4,2,0,3,1]
    assert structural_signature(5,e)==structural_signature(5,[(relabel[u],relabel[v]) for u,v in e])
    assert decode(p)==(5,tuple(e),0,3)
    with pytest.raises(ContractError):encode(5,[(0,1),(0,1)],0,3)
    with pytest.raises(ContractError):decode([5,0,3,2,1,2,0,1])

def test_reachability_public_protocol():
    d=generate();report=audit(d)
    assert d==generate()
    assert report["graphs"]==216 and report["cases"]==432 and report["oracle_agreement"]==432
    assert report["graphs"]==report["structural_signatures"]
    for r in report["splits"].values():
        assert r["always_zero_correct"]==r["direct_edge_correct"]==r["cases"]//2
    assert model_input(d["rows"][0])==tuple(d["rows"][0]["payload"])
    bad=copy.deepcopy(d);bad["rows"][0]["expected"]^=1
    with pytest.raises(ContractError,match="identity/oracle/split"):audit(bad)
    bad=copy.deepcopy(d);bad["rows"][1]=copy.deepcopy(bad["rows"][0])
    with pytest.raises(ContractError):audit(bad)
