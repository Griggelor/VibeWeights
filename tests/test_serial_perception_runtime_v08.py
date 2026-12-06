import copy
import pytest
from vibeweights.abi import ContractError
from vibeweights.qwen3_fragments import _hash
from vibeweights.serial_perception_migration import allocate,CONTRACT,slot
from vibeweights.serial_perception_runtime import validate_projection
from test_serial_inherited_assimilation_v08 import sample


def example():
    s=sample()
    for r in s["heads"]:
        if r["revision"]:
            r["weights"]=[.5 if i==slot(22) else 0. for i in range(32)]
            r["sha256"]=_hash([s["session"],r["owner"],r["peer"],r["revision"],r["episode"],r["previous"],r["weights"]])
    reg=allocate({22,23},{22})
    p={"contract":CONTRACT,"session":s["session"],"checkpoint":s["checkpoint"],"snapshot_sha256":_hash(s),
        "observed":{"22":1,"23":1},"updated":{"22":1},"registry":reg,
        "heads":[{"owner":r["owner"],"peer":r["peer"],"source_revision":r["revision"],
            "source_sha256":r["sha256"],"weights":r["weights"][:]} for r in s["heads"]],
        "new_impulse_sha256":_hash(["numeric-leading-symbol-registry-v1",reg]),
        "runtime_changed":False,"admission_authorized":False}
    return s,p


def test_runtime_projection_preserves_known_and_refuses_new_score_injection():
    s,p=example();assert validate_projection(s,_hash(s),p,_hash(p))==p["registry"]
    bad=copy.deepcopy(p);bad["heads"][0]["weights"][p["registry"]["23"]]=.5
    with pytest.raises(ContractError,match="exact head projection"):validate_projection(s,_hash(s),bad,_hash(bad))
    with pytest.raises(ContractError,match="projection pin"):validate_projection(s,_hash(s),p,"0"*64)
