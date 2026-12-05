import pytest
from vibeweights.abi import ContractError
from vibeweights.managed_serial_application import _weight_cap,_cases
from vibeweights.reachability_protocol import encode


def test_serial_managed_caps_and_qualification_distinctness():
    assert _weight_cap(0)==0
    with pytest.raises(ContractError):_weight_cap(True)
    p=[21,*encode(3,[(0,1),(1,2)],0,2)]
    with pytest.raises(ContractError):_cases([p]*32)
    with pytest.raises(ContractError):_cases([[]]*32)


@pytest.mark.parametrize("policy",["serial-context-causal-v1","serial-context-four-causal-v1"])
def test_episode_integrity_failure_preserves_specific_cause(monkeypatch,policy):
    import json
    import sqlite3
    from vibeweights import managed_serial_application as m
    from vibeweights.qwen3_fragments import _hash
    db=sqlite3.connect(":memory:")
    db.execute("CREATE TABLE social_episodes_v1(session,episode,spec_sha,receipt,receipt_sha)")
    r={"spec_sha256":"pin","session":"s","episode":"e","contract":"social-episodes-v1","verified":False,"released":None}
    db.execute("INSERT INTO social_episodes_v1 VALUES(?,?,?,?,?)",("s","e","pin",json.dumps(r),_hash(r)))
    def corrupt(*args,**kwargs):raise ContractError("serial receipt missing/pin")
    monkeypatch.setattr(m,"verify_history",corrupt)
    with pytest.raises(ContractError,match="managed serial episode policy"):m._episode(db,"s","e",{})
    with pytest.raises(ContractError,match="serial receipt missing/pin"):
        m._episode(db,"s","e",{"credit_policy":policy})
    db.close()


def test_construct_explicit_four_owner_preflight(monkeypatch, tmp_path):
    from vibeweights import managed_serial_application as m
    calls=[]
    def validate(root, rows, *, receiver_count=2):
        calls.append(receiver_count)
        return 40
    def forbidden(*args, **kwargs):
        pytest.fail("construction must not precede budget validation")
    monkeypatch.setattr(m, "validate_material", validate)
    monkeypatch.setattr(m, "GraphNativeCore", forbidden)
    monkeypatch.setattr(m, "LoopedParityCore", forbidden)
    rows=[{"kind":"graph"}]+[{"kind":"receiver"}]*3
    with pytest.raises(ContractError, match="weight budget exceeded"):
        m._construct(tmp_path, rows, 39, receiver_count=3)
    with pytest.raises(ContractError, match="weight budget exceeded"):
        m._construct(tmp_path, rows, 39)
    assert calls==[3,2]


def test_construct_normalizes_relative_material_root_before_validation(monkeypatch,tmp_path):
    from pathlib import Path
    from vibeweights import managed_serial_application as m
    (tmp_path/"material").mkdir()
    monkeypatch.chdir(tmp_path)
    seen=[]
    def validate(root,rows,*,receiver_count):
        seen.append((root,receiver_count))
        assert root==tmp_path/"material"
        assert root.is_absolute()
        return 40
    monkeypatch.setattr(m,"validate_material",validate)
    with pytest.raises(ContractError,match="weight budget exceeded"):
        m._construct(Path("material"),[],39,receiver_count=3)
    assert seen==[(tmp_path/"material",3)]
