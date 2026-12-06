"""Preregistered paired-control contract; no fabricated native evidence."""
import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from vibeweights.abi import ContractError
from vibeweights.serial_persistent_learning import schedule_for,_schedule
from probe_graph_serial_persistent_plasticity import schedule_rows,compare_pair
from vibeweights.social_serial import METRICS

def test_paired_modes_only_differ_in_practice_authority():
    rows={"practice":[{"payload":[23,1]}],"held":[{"payload":[98,1]}]}
    p=schedule_rows(rows,"plastic");f=schedule_rows(rows,"frozen")
    assert _schedule(schedule_for(p))==1 and _schedule(schedule_for(f))==0
    assert [{**r,"learn":False} for r in p]==f
    with pytest.raises(ContractError,match="practice-before-held"):
        schedule_for(list(reversed(p)))

def test_science_negative_is_preserved_in_matched_control():
    def rows(phase):
        return [{"episode":f"{phase}-{i}-{j}","family":f,"structure":None if f=="opaque" else f"{f}-{j}",
                 "expected":None if f=="opaque" else 1.,"released":None if f=="opaque" else [1.],
                 "members":["learned"] if f=="23" else [] if f=="opaque" else ["g","a"],
                 "self_activated":["learned"] if f=="23" else [],
                 "learned_independent":f=="23","learned_causal":1. if f=="23" else 0.,
                 "actual":dict.fromkeys(METRICS,0),"updates":[]}
                for i,f in enumerate(("21","22","23","opaque")) for j in range(8 if f=="opaque" else 16)]
    p={s:rows(s) for s in ("practice","held")};f={s:rows(s) for s in p}
    p["practice"][32]["updates"]=[{"owner":"learned"}]
    result,gates=compare_pair(p,f)
    assert all(gates["plastic"].values()) and all(gates["frozen"].values()) and gates["no_frozen_only_correct"]
    assert result["practice"]["new_head_updates"]==1
    p["held"][0]["released"]=None
    result,gates=compare_pair(p,f)
    assert not gates["plastic"]["old21_retained"] and not gates["no_frozen_only_correct"]
    assert result["held"]["paired"]["frozen_only"]==1
