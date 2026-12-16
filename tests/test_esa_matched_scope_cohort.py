import copy
import pytest
from vibeweights.esa_matched_scope_cohort import TASKS,SUFFIX,manifest,validate_manifest,SPECS,qualify
from vibeweights.esa_public_cohort import manifest as old_manifest

def test_new_matched_scope_cohorts_and_grants():
    for task in TASKS:
        m=manifest(task);p=validate_manifest(m,task)
        old=old_manifest(task)["payload"]
        assert p["owner"]!=old["owner"] and m["sha256"]!=old_manifest(task)["sha256"]
        assert p["permission"]["pool_across_this_cohort"] and not p["permission"]["production"]
        rows=p["practice"]+p["preflight"]+p["held"]
        assert len(rows)==len({r["prompt"] for r in rows})==20
        assert all(r["prompt"].endswith(SUFFIX) for r in rows if r["kind"]!="retention")
        assert len(p["practice"])==9 and len(p["held"])==9 and len(p["preflight"])==2
        assert [r["expected"] for r in p["practice"]].count("unknown")==2
        assert [r["expected"] for r in p["practice"]].count(SPECS[task]["value"])==6
        assert not {r["prompt"] for r in rows if r["kind"]!="retention"} & {r["prompt"] for k in ("practice","preflight","held") for r in old[k]}
        for i,k in ((0,"a"),(2,"b")):
            assert p["practice"][i]["prompt"].replace(SPECS[task]["scope"],f"fictional-esa-{task}-unseen-{k}-664")==p["practice"][i+1]["prompt"]
        with pytest.raises(ValueError):validate_manifest(old_manifest(task),task)
        tamper=copy.deepcopy(m);tamper["payload"]["practice"][0]["expected"]="unknown"
        with pytest.raises(ValueError):validate_manifest(tamper,task)

def test_same_original_gate_no_regrading():
    rows=manifest("capsule")["payload"]["held"]
    p=[{"id":r["id"],"assessment":{"verified":r["kind"]!="acquisition"}} for r in rows]
    c=[{"id":r["id"],"assessment":{"verified":True}} for r in rows]
    assert qualify(rows,p,c)["qualified"]
    assert not qualify(rows,p,p)["qualified"]
    c[-1]["assessment"]["verified"]=False
    assert not qualify(rows,p,c)["qualified"]
