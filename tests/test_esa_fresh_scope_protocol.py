from collections import Counter
import pytest
from vibeweights.esa_fresh_scope_protocol import *
from vibeweights.esa_public_cohort import manifest as old
from vibeweights.esa_matched_scope_cohort import manifest as old2

def test_disjoint_fresh_splits_and_unchanged_gate():
    historical={r["prompt"] for fn in (old,old2) for t in ("capsule","lantern") for k in ("practice","preflight","held") for r in fn(t)["payload"][k] if r["kind"]!="retention"}
    for task in TASKS:
        m=manifest(task);p=validate_manifest(m,task)
        assert [len(p[k]) for k in SPLITS]==[9,2,4,4,9]
        assert all(r["prompt"] not in historical for k in SPLITS for r in p[k] if r["kind"]!="retention")
        assert Counter(r["kind"] for r in p["held"])=={"acquisition":4,"unknown":1,"conditional":1,"scope":1,"retention":2}
        assert len({r["prompt"] for k in SPLITS for r in p[k]})==28
        assert p["split_pins"]=={k:pin(p[k]) for k in SPLITS}
        assert p["permission"]["fit"] is False
        with pytest.raises(ValueError,match="FIT_BLOCKED"):training_rows(m,task)
        fake=[dict(id=r["id"],assessment={"verified":r["kind"]!="acquisition"}) for r in p["held"]]
        good=[dict(id=r["id"],assessment={"verified":True}) for r in p["held"]]
        assert qualify(p["held"],fake,good)["qualified"]
        bad=[dict(x) for x in good];bad[-1]=dict(id=bad[-1]["id"],assessment={"verified":False})
        assert not qualify(p["held"],fake,bad)["qualified"]

def test_matched_scope_pair_and_tamper():
    for task in TASKS:
        m=manifest(task);p=m["payload"];s=SPECS[task]
        for k in ("practice","development","calibration","held"):
            a,b=p[k][:2]
            missing=f"fictional-esa-{task}-{k}-missing-a-675"
            assert a["prompt"].replace(s["scope"],missing)==b["prompt"]
            assert a["expected"]==s["value"] and b["expected"]=="unknown"
        p["permission"]["fit"]=True
        with pytest.raises(ValueError):validate_manifest(m,task)
