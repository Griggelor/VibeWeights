import copy
import hashlib
import json
import zipfile
from pathlib import Path
import sys
import numpy as np
import pytest
from vibeweights.esa_public_cohort import TASKS,PARENT,manifest,assess,qualify
from vibeweights.esa_rounding import digest
from vibeweights.esa_material_plan import build_plan,reconstruct_snapshot,combine_average
from vibeweights.esa_factor import relative_factor_error
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from audit_esa_native_sources import checked_zip,validate_report,REVISION,CONTRACT

def synthetic(shared=True):
    rng=np.random.default_rng(42)
    a=rng.standard_normal((8,4)).astype(np.float32)
    b=rng.standard_normal((12,4)).astype(np.float32)
    f={}
    for i,t in enumerate(TASKS):
        f[t]={"left":(a@rng.standard_normal((4,4)).astype(np.float32) if shared else
                     rng.standard_normal((8,4)).astype(np.float32)),
              "right":b.copy() if shared else rng.standard_normal((12,4)).astype(np.float32)}
    r={t:dict(task=t,qualified=True,parent_sha256=PARENT,grant_sha256=manifest(t)["sha256"],
              zip_sha256="a"*64,report_sha256="b"*64,parent_material_sha256="c"*64,
              factor_identity={k:digest(x) for k,x in f[t].items()}) for t in TASKS}
    return r,f

def test_frozen_plan_shared_and_no_input_mutation():
    r,f=synthetic()
    before=copy.deepcopy(f)
    plan,arrays=build_plan(r,f)
    p=plan["payload"]
    assert len(p["rows"])==2 and not p["semantic_evidence"] and not p["held_answer_used_for_representation"]
    for row in p["rows"]:
        assert max(row["task_relative_errors"].values())<1e-6
        assert row["snapshot_bytes"]<=p["common_frozen_byte_ceiling"]
        snap={k.split("__")[1]:v for k,v in arrays.items() if k.startswith(row["label"]+"__")}
        for t in TASKS:
            assert relative_factor_error((f[t]["left"],f[t]["right"]),reconstruct_snapshot(snap,t))<1e-6
    for t in TASKS:
        for k in f[t]:np.testing.assert_array_equal(f[t][k],before[t][k])

def test_independent_and_unqualified_fail_closed():
    r,f=synthetic(False)
    p,_=build_plan(r,f)
    assert max(p["payload"]["rows"][0]["task_relative_errors"].values())>.01
    r[TASKS[0]]["qualified"]=False
    with pytest.raises(ValueError):build_plan(r,f)
    r,f=synthetic()
    f[TASKS[0]]["left"][0,0]+=1
    with pytest.raises(ValueError):build_plan(r,f)
    r,f=synthetic()
    r[TASKS[0]]["parent_material_sha256"]="d"*64
    with pytest.raises(ValueError):build_plan(r,f)

def test_average_is_fixed_and_exact_small_oracle():
    _,f=synthetic()
    a,b=[(f[t]["left"],f[t]["right"]) for t in TASKS]
    c=combine_average(a,b)
    np.testing.assert_allclose(c[0]@c[1].T,.5*(a[0]@a[1].T+b[0]@b[1].T),atol=2e-6)

def receipts(task,rows,parent=False):
    out=[]
    for row in rows:
        value="Unknown" if parent and row["kind"]=="acquisition" else row["expected"]
        answer=dict(text=value,terminated=True,tokens=[1,2],prefix_sha256="a"*64)
        out.append(dict(id=row["id"],answer=answer,assessment=assess(row,answer)))
    return out

def report_fixture():
    t=TASKS[0];m=manifest(t);p=m["payload"]
    arms=dict(parent=receipts(t,p["held"],True),child=receipts(t,p["held"]))
    r=dict(contract=CONTRACT,task=t,manifest_sha256=m["sha256"],admission=False,historical_private_material=False,
           source=dict(repo="microsoft/Phi-4-mini-instruct",revision=REVISION,state_sha256=PARENT),
           projection="model.layers.31.mlp.down_proj.weight",explicit=receipts(t,p["preflight"]),
           anchor_attempts=[dict(task={"id":i},assessment={"verified":True}) for i in
                ("anchor-symbol","anchor-addition","anchor-unknown","anchor-scope")],
           status="SOURCE_QUALIFIED",training_steps=16,source_qualified=True,frozen_before_held=True,
           construction=dict(steps=16,rank=4,relative_cap=.03,parent_state_sha256=PARENT,status="CONSTRUCTED",
                             probe={"passed":True}),arms=arms,source_gate=qualify(p["held"],arms["parent"],arms["child"]))
    cold=dict(report_sha256="a"*64,admission=False,status="COLD_EXACT",native_calls=18,source_qualified=True)
    return t,m,r,cold

def test_recompute_qualification_from_original_answers():
    t,m,r,cold=report_fixture()
    assert validate_report(t,m,r,cold,"a"*64)
    r["arms"]["child"][0]["answer"]["text"]="wrong"
    with pytest.raises(ValueError):validate_report(t,m,r,cold,"a"*64)

def test_original_refusal_is_not_qualification():
    t,m,r,cold=report_fixture()
    r.update(status="PREFLIGHT_REFUSED",training_steps=0,source_qualified=False)
    r["explicit"][0]["answer"]["text"]="wrong"
    r["explicit"][0]["assessment"]=assess(m["payload"]["preflight"][0],r["explicit"][0]["answer"])
    cold.update(status="NO_CHILD_REFUSED",source_qualified=False)
    assert not validate_report(t,m,r,cold,"a"*64)
    with pytest.raises(ValueError):validate_report(t,m,r,cold,"b"*64)

def test_zip_exact_digest_and_no_unexpected_members(tmp_path):
    p=tmp_path/"a.zip"
    with zipfile.ZipFile(p,"w") as z:z.writestr("report.json","{}")
    h=hashlib.sha256(p.read_bytes()).hexdigest()
    assert checked_zip(p,h)=={"report.json":b"{}"}
    with pytest.raises(ValueError):checked_zip(p,"a"*64)
    with zipfile.ZipFile(p,"w") as z:z.writestr("../report.json","{}")
    with pytest.raises(ValueError):checked_zip(p,hashlib.sha256(p.read_bytes()).hexdigest())
