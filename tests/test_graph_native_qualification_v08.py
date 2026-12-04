import pytest
from vibeweights.abi import ContractError
from vibeweights.graph_native_core import graph_part,TASK_TAGS,TAG
from vibeweights.graph_native_qualification import expected,audit_cases
from vibeweights.reachability_protocol import encode


def test_native_tasks_and_independent_labels():
    p=encode(4,[(0,1),(1,2)],0,2)
    assert graph_part(p)==(TAG,*p)
    assert len(set(TASK_TAGS.values()))==3
    assert graph_part(p,task="majority")[0]==TASK_TAGS["majority"]
    assert expected(p)=={"reachability":1.,"majority":1.,"second":1.}
    with pytest.raises(ContractError):graph_part(p,task="invalid")
    with pytest.raises(ContractError):audit_cases([list(p)]*48)


def test_second_fixture_transport_preflight():
    from vibeweights.continual_graph_experiment import draw_second
    rows=draw_second((),seed=169101,plan=(("structure_ood",9,2),),max_payload=48)
    assert len(rows)==4 and all(len(r["payload"])<=48 for r in rows)
    with pytest.raises(ContractError):draw_second((),seed=169101,plan=(),max_payload=True)
