import copy
import pytest
from vibeweights.esa_public_cohort import TASKS,manifest,validate_manifest,assess,qualify

def test_public_manifest_exact_disjoint_and_authorization():
    for task in TASKS:
        m=manifest(task);p=validate_manifest(m,task)
        assert p["permission"]["pool_across_this_cohort"] and not p["permission"]["production"]
        assert not p["permission"]["historical_private_material"]
        assert len(p["practice"])==9 and len(p["preflight"])==2 and len(p["held"])==9
        prompts=[r["prompt"] for key in ("practice","preflight","held") for r in p[key]]
        assert len(prompts)==len(set(prompts))
        bad=copy.deepcopy(m);bad["payload"]["permission"]["pool_across_this_cohort"]=False
        with pytest.raises(ValueError):validate_manifest(bad,task)

def test_bounded_assessment_and_termination():
    r=manifest("capsule")["payload"]["held"][0]
    assert assess(r,{"text":"Ribbed capsules only.","terminated":True})["verified"]
    assert not assess(r,{"text":"Not ribbed.","terminated":True})["verified"]
    assert not assess(r,{"text":"Ribbed or dotted","terminated":True})["verified"]
    assert not assess(r,{"text":"Ribbed","terminated":False})["verified"]

def test_qualification_requires_real_acquisition_and_controls():
    rows=manifest("capsule")["payload"]["held"]
    p=[{"id":r["id"],"assessment":{"verified":r["kind"]!="acquisition"}} for r in rows]
    c=[{"id":r["id"],"assessment":{"verified":True}} for r in rows]
    assert qualify(rows,p,c)["qualified"]
    c[-1]["assessment"]["verified"]=False
    assert not qualify(rows,p,c)["qualified"]
    assert not qualify(rows,p,p)["qualified"]
    with pytest.raises(ValueError):qualify(rows,p,c[:-1])
