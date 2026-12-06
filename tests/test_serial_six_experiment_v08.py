import pytest
from vibeweights.abi import ContractError
from vibeweights.social_serial import subsets,SIX_POLICY,PERSISTENT_POLICY
from vibeweights.serial_six_experiment import schedule

def test_full_six_subsets_without_expanding_old_cap():
    owners=list("abcdef")
    assert len(subsets(owners,limit=6))==64
    with pytest.raises(ContractError):subsets(owners,limit=5)
    assert len(subsets(owners[:5],limit=5))==32
    assert SIX_POLICY!=PERSISTENT_POLICY

def test_fixed_practice_then_frozen_schedule():
    data={p:[{"payload":[24,i]} for i in range(104)] for p in ("practice","held")}
    rows=schedule(data)
    assert len(rows)==208 and all(r["learn"] and r["shots"]==2 for r in rows[:104])
    assert all(not r["learn"] and r["shots"]==0 for r in rows[104:])
    assert len({r["episode"] for r in rows})==208
