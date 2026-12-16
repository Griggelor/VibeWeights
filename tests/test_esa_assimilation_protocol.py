import copy
import numpy as np
import pytest
from vibeweights.esa_public_cohort import TASKS,PARENT,manifest
from vibeweights.esa_rounding import digest
from vibeweights.esa_material_plan import build_plan
from vibeweights.esa_assimilation_plan import verify_plan,arm_factors
from vibeweights.esa_assimilation_cohort import ARMS,fresh,assess_fresh,score,contrast

def test_fresh_cohort_disjoint_and_composition_strict():
    rows=fresh()
    assert len(rows)==14 and len(ARMS)==10 and len(set(ARMS))==10
    q=next(r for r in rows if r["kind"]=="composition")
    assert assess_fresh(q,{"text":"Ribbed, amber.","terminated":True})["verified"]
    assert not assess_fresh(q,{"text":"Dotted, amber.","terminated":True})["verified"]
    assert not assess_fresh(q,{"text":"Ribbed, amber.","terminated":False})["verified"]
    a=[dict(id=r["id"],answer={"text":r["expected"],"terminated":True},
            assessment=assess_fresh(r,{"text":r["expected"],"terminated":True})) for r in rows]
    s=score(a)
    assert s==dict(acquisition={"capsule":3,"lantern":3},composition=2,conditional=2,unknown=2,retention=2)
    assert contrast(a,a)["paired_losses"]==[]
    with pytest.raises(ValueError):score(a[:-1])

def test_arm_material_inventory_and_exact_readback():
    rng=np.random.default_rng(42)
    f={t:{"left":rng.normal(size=(8,4)).astype(np.float32),"right":rng.normal(size=(12,4)).astype(np.float32)} for t in TASKS}
    r={t:dict(task=t,qualified=True,parent_sha256=PARENT,grant_sha256=manifest(t)["sha256"],
              zip_sha256="a"*64,report_sha256="b"*64,parent_material_sha256="c"*64,
              factor_identity={k:digest(v) for k,v in f[t].items()}) for t in TASKS}
    p,arrays=build_plan(r,f)
    verify_plan(p,arrays,r)
    for arm in ARMS:
        x=arm_factors(arm,arrays)
        if arm=="parent":assert x is None;continue
        k=8 if arm.endswith("average") else 4
        assert x[0].shape==(8,k) and x[1].shape==(12,k)
        if arm.startswith("independent-"):
            t=arm.split("-")[1]
            np.testing.assert_array_equal(x[0],f[t]["left"])
            np.testing.assert_array_equal(x[1],f[t]["right"])
    bad=copy.deepcopy(arrays);bad["forward__u"][0,0]+=1
    with pytest.raises(ValueError):verify_plan(p,bad,r)
    bad=copy.deepcopy(r);bad["capsule"]["qualified"]=False
    with pytest.raises(ValueError):verify_plan(p,arrays,bad)
    with pytest.raises(ValueError):arm_factors("best-held",arrays)
