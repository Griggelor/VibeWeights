import pytest
from vibeweights.abi import ContractError
from vibeweights.qwen3_fragments import _hash
from vibeweights.serial_requested_acquisition import _grant,POLICY,CONTROLS


def test_local_bid_is_not_permission_and_grant_binds_cost_and_data():
    bid={"id":"bid","requested_teacher_cases":48,"requested_held_cases":32,"required_child_bytes":99232}
    plan={"chosen":["bid"]}
    g={"contract":POLICY,"learning_plan_sha256":_hash(plan),"bid_id":"bid","teacher_sha256":"a"*64,
        "held_sha256":"b"*64,"seed":159001,"max_teacher_cases":48,"max_held_cases":32,
        "max_child_bytes":99232,"max_staged_bytes":595392,"controls":list(CONTROLS),"experimental_only":True}
    _grant(g,_hash(g),bid,plan,"a"*64,"b"*64,159001)
    for k in ("max_teacher_cases","max_held_cases","max_child_bytes","max_staged_bytes"):
        bad={**g,k:g[k]-1}
        with pytest.raises(ContractError,match="grant capacity"):_grant(bad,_hash(bad),bid,plan,"a"*64,"b"*64,159001)
    with pytest.raises(ContractError,match="explicit experiment grant"):_grant(g,"0"*64,bid,plan,"a"*64,"b"*64,159001)
    with pytest.raises(ContractError,match="explicit experiment grant"):_grant(g,_hash(g),bid,plan,"a"*64,"c"*64,159001)
