"""Science gate regression, no fabricated native evidence."""
import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from probe_graph_serial_persistent_retention import scientific, summarize, audit_fresh
from vibeweights.social_serial import METRICS
from vibeweights.abi import ContractError

def rows():
    return [{"family":f,"expected":None if f=="opaque" else 1.,"released":None if f=="opaque" else [1.],
             "members":["learned"] if f=="23" else [] if f=="opaque" else ["g","a"],
             "self_activated":["learned"] if f=="23" else [],"learned_independent":f=="23",
             "learned_causal":1. if f=="23" else 0.,"actual":dict.fromkeys(METRICS,0)}
            for f in ("21","22","23","opaque") for _ in range(8 if f=="opaque" else 16)]

def test_science_gates_and_negative_preservation():
    r=rows()
    assert all(scientific(summarize(r)).values())
    r[0]["released"]=None
    assert scientific(summarize(r))["old21_retained"] is False
    r[32]["members"].append("g")
    assert scientific(summarize(r))["no_old_on_new"] is False
    r[-1]["actual"]["native_forwards"]=1
    assert scientific(summarize(r))["opaque_abstention"] is False

def test_missing_history_or_phase_refused():
    with pytest.raises(ContractError,match="exclusion/phase"):
        audit_fresh({"before":[],"after":[]},[])
