from types import SimpleNamespace
import pytest
from vibeweights.abi import ContractError
from vibeweights.logical_workload import measure,_add,empty

def test_hybrid_workload():
    source="a"*64
    row={"source":source,"segments":[3,7],"blocks":5,"recurrent_blocks":4,"readout_macs":24}
    core=SimpleNamespace(logical_workload=lambda _:row)
    pop=SimpleNamespace(cores={"r":core})
    receipt={"members":["r"],"core_calls":1,"payload":[1]}
    result=measure(pop,receipt)
    assert result["native"][source]=={"native_forwards":2,"embedding_tokens":10,
        "token_block_visits":50,"causal_pair_block_visits":34,"recurrent_token_visits":40}
    doubled=measure(SimpleNamespace(cores={'r':core,'s':core}),{**receipt,'members':['r','s'],'core_calls':2})
    assert doubled['native'][source]['recurrent_token_visits']==80
    total=empty();_add(total,result);_add(total,result)
    assert total["native"][source]["recurrent_token_visits"]==80
    for invalid in (-1,6,True):
        core.logical_workload=lambda _:{**row,"recurrent_blocks":invalid}
        with pytest.raises(ContractError):measure(pop,receipt)
