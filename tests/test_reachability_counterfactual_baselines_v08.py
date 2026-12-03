import torch
import pytest
from vibeweights.abi import ContractError
from vibeweights.reachability_counterfactual import generate,SEEDS
from vibeweights.reachability_protocol import decode,closure_oracle
from vibeweights.reachability_baselines import score,relabel,statistics,fit_ridge,evaluate

def test_counterfactual_pair_scoring_and_control():
    rows=generate()["rows"]
    for seed in SEEDS:
        train=[r for r in rows if r["seed"]==seed and r["split"]=="practice"]
        test=[r for r in rows if r["seed"]==seed and r["split"]=="holdout"]
        w,b=fit_ridge(torch.stack([statistics(r["payload"]) for r in train]),[r["expected"] for r in train])
        p=evaluate(w,b,torch.stack([statistics(r["payload"]) for r in test]))
        rel=[relabel(r["payload"],seed=seed,graph_id=r["pair_id"]) for r in test]
        assert all(closure_oracle(q)==r["expected"] for r,q in zip(test,rel))
        for i in range(0,len(test),2):
            assert decode(rel[i])[::2]==decode(rel[i+1])[::2]
            assert decode(rel[i])[3]==decode(rel[i+1])[3]
            assert statistics(rel[i]).equal(statistics(rel[i+1]))
        q=evaluate(w,b,torch.stack([statistics(x) for x in rel]))
        result=score(test,p,q,pair_key="pair_id")
        assert result["correct"]==result["relabel_correct"]==8
        assert result["both_correct_graphs"]==result["relabel_both_correct_graphs"]==0
        with pytest.raises(ContractError,match="graph pairing"):score(test,p,q)
        labels=[r["expected"] for r in test]
        assert score(test,labels,labels,pair_key="pair_id")["both_correct_graphs"]==8
