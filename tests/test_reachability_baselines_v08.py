import torch
import pytest
from vibeweights.abi import ContractError
from vibeweights.reachability_baselines import statistics,adjacency,relabel,fit_ridge,evaluate,score,DATA_SHA
from vibeweights.reachability_protocol import generate,audit,bfs_oracle,closure_oracle,decode,structural_signature

def test_controls_and_relabel():
    data=generate();assert audit(data)["dataset_sha256"]==DATA_SHA
    rows=data["rows"]
    for row in rows:
        p=row["payload"];q=relabel(p,seed=row["seed"],graph_id=row["graph_id"])
        assert bfs_oracle(q)==closure_oracle(q)==row["expected"]
        n,e,s,t=decode(q);assert structural_signature(n,e)==row["structure"]
        assert statistics(p).shape==(12,) and adjacency(p).shape==(180,)
    practice=[r for r in rows if r["seed"]==139001 and r["split"]=="practice"]
    test=[r for r in rows if r["seed"]==139001 and r["split"]=="holdout"]
    w,b=fit_ridge(torch.stack([statistics(r["payload"]) for r in practice]),[r["expected"] for r in practice])
    p=evaluate(w,b,torch.stack([statistics(r["payload"]) for r in test]))
    q=evaluate(w,b,torch.stack([statistics(relabel(r["payload"],seed=r["seed"],graph_id=r["graph_id"])) for r in test]))
    result=score(test,p,q);assert result["graphs"]==8 and result["cases"]==16
    with pytest.raises(ContractError,match="practice budget"):
        fit_ridge(torch.zeros(16,12),[0,1]*8)
    with pytest.raises(ContractError,match="case count"):score(test,p,[])


def test_native_encoder_mode_contract():
    from vibeweights.fragment_adapters import MODES,POOLINGS
    from vibeweights.reachability_baselines import ENCODER_ARMS,POOLING
    assert tuple(mode for mode,_ in ENCODER_ARMS)==("embedding-only","random","pretrained")
    assert all(mode in MODES for mode,_ in ENCODER_ARMS) and POOLING in POOLINGS
