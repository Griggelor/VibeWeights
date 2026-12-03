import copy
import pytest
from vibeweights.abi import ContractError
from vibeweights.reachability_counterfactual import generate,audit,edge_swap
from vibeweights.reachability_baselines import statistics
from vibeweights.reachability_protocol import decode

def test_counterfactual_protocol():
    data=generate();report=audit(data)
    assert report["pairs"]==216 and report["graphs"]==report["cases"]==432
    assert report["prior_excluded_structures"]==216
    assert report["local_statistics_identical_pairs"]==216
    assert report["oracle_agreement"]==432
    assert all(v["any_deterministic_local_statistics_correct"]*2==v["cases"] and v["any_deterministic_local_statistics_both_correct"]==0 for v in report["splits"].values())
    assert audit(generate())==report
    bad=copy.deepcopy(data);bad["rows"][0]["expected"]^=1
    with pytest.raises(ContractError):audit(bad)
    bad=copy.deepcopy(data);bad["rows"][0]["pair_id"]="0"*64
    with pytest.raises(ContractError):audit(bad)
    a,b=data["rows"][:2]
    assert statistics(a["payload"]).equal(statistics(b["payload"]))
    assert edge_swap(decode(a["payload"])[1],decode(b["payload"])[1])

def test_swap_contract():
    assert edge_swap(((0,1),(2,3)),((0,3),(2,1)))
    assert not edge_swap(((0,1),(2,3)),((0,3),(1,2)))
