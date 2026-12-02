import importlib.util
import json
from pathlib import Path
import sys
import pytest

SPEC=importlib.util.spec_from_file_location("target_suite",Path(__file__).resolve().parents[1]/"scripts/probe_target_suite.py")
suite=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(suite)

def test_target_suite_plan_is_explicit(tmp_path):
    p=suite.plan(tmp_path,tmp_path/"out","cuda:0",2048,tmp_path/"data",tmp_path/"pins",tmp_path/"wsp",tmp_path/"ref",True)
    assert [x[0] for x in p]==["operators","wsp","qwen","olmicro","mixed"]
    assert all(x[1][0]==sys.executable and x[1][x[1].index("--device")+1]=="cuda:0" for x in p)
    assert "--require-windows" in p[0][1] and "--require-windows" in p[-1][1]
    assert p[-1][1][p[-1][1].index("--budget-bytes")+1]=="2048"

def test_child_failure_stops_and_keeps_log(tmp_path):
    out=tmp_path/"out";out.mkdir()
    stages=[("operators",[sys.executable,"-c","print('failure marker');raise SystemExit(2)"],out/"operators.json"),
            ("mixed",[sys.executable,"-c","raise SystemExit(0)"],out/"mixed.json")]
    rows=suite.execute(tmp_path,out,stages,"cpu",2048,10)
    assert len(rows)==1 and rows[0]["status"]=="FAIL" and rows[0]["returncode"]==2
    assert b"failure marker" in (out/"operators.log").read_bytes()
    assert rows[0]["log_sha256"]==suite.sha(out/"operators.log")
    assert not (out/"mixed.log").exists()

def test_report_rejects_wrong_device_or_missing_proof():
    r=dict(status="COMPLETED",device="cuda:0",backend="torch",passed=161,comparisons=168,
           cache_budget_refusals=1,max_cache_payload_bytes=32)
    assert suite.verify("wsp",r,"cuda:0",2048)
    assert not suite.verify("wsp",r,"cpu",2048)
    assert not suite.verify("wsp",{**r,"cache_budget_refusals":0},"cuda:0",2048)
    assert not suite.verify("wsp",{**r,"status":"FAIL"},"cuda:0",2048)

def test_reference_must_match_pinned_bytes(tmp_path,monkeypatch):
    (tmp_path/"reference.safetensors").write_bytes(b"fixture")
    (tmp_path/"reference.json").write_text(json.dumps({"reference_sha256":"0"*64}))
    with pytest.raises(ValueError,match="digest mismatch"):suite.validate_reference(tmp_path)
    pin=suite.sha(tmp_path/"reference.safetensors")
    monkeypatch.setattr(suite,"REFERENCE_SHA",pin)
    (tmp_path/"reference.json").write_text(json.dumps({"reference_sha256":pin}))
    suite.validate_reference(tmp_path)


def test_scoped_memory_required_in_upgraded_suite():
    names=["initial_admission_and_inference","release_owned_weights","cold_weight_preparation","budgeted_warm_inference"]
    host={"source":"test","process_resident_bytes":1}
    r={"contract":"scoped-native-memory-v1","device":"cpu","phases":[{"name":n,"elapsed_seconds":0.,
         "host_before":host,"host_after":host,"allocator_before":None,"allocator_after":None} for n in names]}
    assert suite.verify_memory(r,"cpu")
    assert not suite.verify_memory(r,"cuda:0")
    assert not suite.verify_memory({**r,"phases":r["phases"][:-1]},"cpu")


def test_extended_target_suite_and_strict_strix_identity(tmp_path):
    from vibeweights.device_preflight import is_strix_halo_target
    p=suite.plan(tmp_path,tmp_path/'out','cuda:0',2048,tmp_path/'data',tmp_path/'pins',tmp_path/'wsp',tmp_path/'ref',True,extended=True,strix_halo=True)
    assert [x[0] for x in p]==['operators','wsp','qwen','olmicro','mixed','mixed-q8','restart-save','restart-restore']
    assert '--require-strix-halo' in p[0][1] and '--q8' in p[5][1]
    assert '--retention-diagnostic' in p[4][1] and '--retention-diagnostic' in p[5][1]
    assert all(x[1][x[1].index('--device')+1]=='cuda:0' for x in p)
    assert is_strix_halo_target('Windows','7.2.1','gfx1151:sramecc-:xnack-')
    assert not is_strix_halo_target('Windows','7.2.1','gfx1100')
    assert not is_strix_halo_target('Linux','7.2.1','gfx1151')
    assert not is_strix_halo_target('Windows',None,'gfx1151')
    assert not is_strix_halo_target('Windows','7.2.1',None)

def test_restart_report_requires_verified_and_negative_paths():
    good={'contract':'native-numeric-application-v1','verified':True,'status':'VERIFIED','output':[-1.,1.,1.]}
    bad={'contract':'native-numeric-application-v1','verified':False,'status':'UNVERIFIED','output':None}
    r={'status':'COMPLETED','device':'cpu','sha256':'1'*64,'positive':good,'negative':bad}
    assert suite.verify('restart-save',r,'cpu',2048)
    assert not suite.verify('restart-save',{**r,'negative':good},'cpu',2048)
    rr={**r,'old_checkpoint':'1'*64,'new_checkpoint':'2'*64,'exact_historical_replay':True,'new_verified':good,'verifier_calls_after_new':4}
    assert suite.verify('restart-restore',rr,'cpu',2048)
    assert not suite.verify('restart-restore',{**rr,'exact_historical_replay':False},'cpu',2048)
    assert not suite.verify('restart-restore',{**rr,'device':'cuda:0'},'cpu',2048)
