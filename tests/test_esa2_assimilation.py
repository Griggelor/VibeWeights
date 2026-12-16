import copy
import numpy as np
import pytest
from vibeweights.esa_matched_scope_cohort import TASKS,PARENT,manifest
from vibeweights.esa_public_cohort import manifest as old_manifest
from vibeweights.esa_rounding import digest
from vibeweights.esa2_assimilation_plan import build_plan,verify_plan,arm_factors
from vibeweights.esa_material_plan import build_plan as old_build
from vibeweights.esa_assimilation_plan import verify_plan as old_verify
from vibeweights.esa2_assimilation_cohort import fresh,ARMS,assess_fresh,score

def fixture():
    rng=np.random.default_rng(42)
    f={t:{"left":rng.normal(size=(8,4)).astype(np.float32),"right":rng.normal(size=(12,4)).astype(np.float32)} for t in TASKS}
    r={t:dict(task=t,qualified=True,parent_sha256=PARENT,grant_sha256=manifest(t)["sha256"],
              zip_sha256="a"*64,report_sha256="b"*64,parent_material_sha256="c"*64,
              factor_identity={k:digest(v) for k,v in f[t].items()}) for t in TASKS}
    return r,f

def test_new_source_grants_and_schema_separate():
    r,f=fixture()
    plan,arrays=build_plan(r,f)
    assert verify_plan(plan,arrays,r)["schema"]=="esa2b.frozen-material-plan.v1"
    for arm in ARMS:
        a=arm_factors(arm,arrays)
        assert a is None if arm=="parent" else a[0].shape[1]==(8 if arm.endswith("average") else 4)
    with pytest.raises(ValueError):old_build(r,f)
    with pytest.raises(ValueError):old_verify(plan,arrays,r)
    mixed=copy.deepcopy(r);mixed["capsule"]["grant_sha256"]=old_manifest("capsule")["sha256"]
    with pytest.raises(ValueError):build_plan(mixed,f)
    with pytest.raises(ValueError):verify_plan(plan,arrays,mixed)
    refused=copy.deepcopy(r);refused["lantern"]["qualified"]=False
    with pytest.raises(ValueError):build_plan(refused,f)
    changed=copy.deepcopy(arrays);changed["forward__u"][0,0]+=1
    with pytest.raises(ValueError):verify_plan(plan,changed,r)

def test_new_fresh_composition_not_old_answer():
    rows=fresh()
    assert len(rows)==14
    r=next(x for x in rows if x["kind"]=="composition")
    assert assess_fresh(r,{"text":"Dotted, violet.","terminated":True})["verified"]
    assert not assess_fresh(r,{"text":"Ribbed, amber.","terminated":True})["verified"]
    assert not assess_fresh(r,{"text":"Dotted, violet.","terminated":False})["verified"]
    a=[dict(id=x["id"],answer={"text":x["expected"],"terminated":True},
        assessment=assess_fresh(x,{"text":x["expected"],"terminated":True})) for x in rows]
    assert score(a)==dict(acquisition={"capsule":3,"lantern":3},composition=2,conditional=2,unknown=2,retention=2)
