from types import SimpleNamespace
import pytest
from vibeweights.abi import ContractError
from vibeweights.logical_workload import measure

def test_segment_specific_recurrence():
    source="a"*64
    row={"source":source,"segments":[3,7],"blocks":0,"segment_blocks":[2,6],"readout_macs":24}
    core=SimpleNamespace(logical_workload=lambda _:row)
    pop=SimpleNamespace(cores={"r":core})
    receipt={"members":["r"],"core_calls":1,"payload":[1]}
    result=measure(pop,receipt)
    assert result["native"][source]=={"native_forwards":2,"embedding_tokens":10,
        "token_block_visits":48,"causal_pair_block_visits":180}
    assert result["readout_macs"]==24
    for changes in ({"segment_blocks":[1]},{"segment_blocks":[2,True]},{"blocks":1},
                    {"segment_blocks":[2,4097]}):
        core.logical_workload=lambda _,c=changes:{**row,**c}
        with pytest.raises(ContractError):measure(pop,receipt)
