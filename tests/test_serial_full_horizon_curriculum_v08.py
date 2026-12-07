import random
from pathlib import Path
import sys
import pytest
from vibeweights.serial_shortest_skill import independent_distance
from vibeweights.reachability_protocol import encode
from vibeweights.abi import ContractError

def test_full_horizon_pair_construction(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1]/"scripts"))
    from probe_graph_serial_full_horizon_curriculum import make_rows,PAIR_DISTANCES
    rng=random.Random(228101);seen=set()
    for pair in PAIR_DISTANCES:
        rows=make_rows(rng,seen,"teacher",pair,False,"reachable-pair")
        assert {r["distance"] for r in rows}==set(pair)
        assert rows[0]["old_vector"]==rows[1]["old_vector"]
        assert {r["expected"] for r in rows}=={0,1}
        assert all(independent_distance(r["payload"])==r["distance"] for r in rows)
    assert len(seen)==6
    rows=make_rows(rng,seen,"teacher",(9,),True,"mixed-control")
    assert {r["distance"] for r in rows}=={9,None}
    assert rows[0]["old_vector"][:4]==rows[1]["old_vector"][:4]
