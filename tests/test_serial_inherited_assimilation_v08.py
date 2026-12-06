import copy
import pytest
from vibeweights.abi import ContractError
from vibeweights.qwen3_fragments import _hash
from vibeweights.serial_inherited_assimilation import SNAPSHOT,FORK,validate_snapshot,_verify_record,_keys
from vibeweights.social_serial import ASSIMILATION_POLICY
from vibeweights.managed_serial_application import IMPULSE


def sample():
    owners={k:("a"*64) for k in ("a","b","g","z")}
    rows=[]
    for o,p in _keys(owners):
        rev=int(o=="g" and p=="")
        ep="practice" if rev else ""
        w=[.5]*32 if rev else [0.]*32
        rows.append({"owner":o,"peer":p,"revision":rev,"episode":ep,"previous":"","weights":w,
            "sha256":_hash(["source",o,p,rev,ep,"",w]) if rev else ""})
    return {"contract":SNAPSHOT,"session":"source","checkpoint":"b"*64,"authorization_sha256":"c"*64,
        "boundary":{"head_revisions":1,"head_chain_sha256":"d"*64,"population_sha256":"e"*64},
        "owners":owners,"heads":rows}


def test_exact_old_heads_and_neutral_missing_slots():
    s=sample();rows=validate_snapshot(s,_hash(s))
    assert len(rows)==16 and rows["g",""]["revision"]==1 and rows["a",""]["weights"]==[0.]*32
    bad=copy.deepcopy(s);bad["heads"][0]["weights"][0]=.1
    with pytest.raises(ContractError,match="neutral absent head"):validate_snapshot(bad,_hash(bad))
    bad=copy.deepcopy(s);next(r for r in bad["heads"] if r["revision"])["weights"][0]=.1
    with pytest.raises(ContractError,match="head digest"):validate_snapshot(bad,_hash(bad))
    with pytest.raises(ContractError,match="identity"):validate_snapshot(s,"f"*64)


def test_fork_cannot_replace_original_owner_or_relabel_checkpoint():
    s=sample();spec={"cores":{**s["owners"],"learned":"f"*64},"credit_policy":ASSIMILATION_POLICY,"impulse_source_sha256":IMPULSE}
    r={"contract":FORK,"session":"fork","population_sha256":_hash(spec),"snapshot_sha256":_hash(s),
        "snapshot":s,"acquisition_sha256":"1"*64}
    assert len(_verify_record(r,_hash(r),spec,"fork"))==16
    bad={**spec,"cores":{**spec["cores"],"g":"2"*64}}
    r={**r,"population_sha256":_hash(bad)}
    with pytest.raises(ContractError,match="retained owners"):_verify_record(r,_hash(r),bad,"fork")
