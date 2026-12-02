import sys
import json
import zipfile
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from verify_target_reference_archive import verify,sha,STAGES

def archive(tmp_path,files,kind,ref):
    p=tmp_path/"archive.zip"
    with zipfile.ZipFile(p,"w") as z:
        for name,value in files.items():z.writestr(name,value)
    raw=p.read_bytes()
    return p,{"kind":kind,"bytes":len(raw),"outer_sha256":sha(raw),"reference_sha256":ref,"id":1,"run":2}

def test_original_reference_integrity(tmp_path):
    material=b"reference";ref=sha(material)
    meta={"reference_sha256":ref,"cases":[5,31],"atol":2e-5,"rtol":2e-5}
    p,pin=archive(tmp_path,{"reference.safetensors":material,"reference.json":json.dumps(meta)},"olmicro-reference",ref)
    assert verify(p,pin)["reference_sha256"]==ref
    with pytest.raises(ValueError,match="outer digest"):verify(p,{**pin,"outer_sha256":"0"*64})
    with pytest.raises(ValueError,match="reference identity"):verify(p,{**pin,"reference_sha256":"0"*64})

def test_suite_child_digests(tmp_path):
    ref="a"*64;files={};rows=[]
    for name in STAGES:
        log=name+".log";report="operators.json" if name=="operators" else name+"/report.json"
        files[log]=b"log";files[report]=json.dumps({"reference_sha256":ref}).encode()
        rows.append({"name":name,"status":"PASS","returncode":0,"log":log,"report":report,
                     "log_sha256":sha(files[log]),"report_sha256":sha(files[report])})
    files["suite.json"]=json.dumps({"contract":"target-device-suite-v1","status":"PASS","device":"cpu",
        "reference_sha256":ref,"budget_bytes":2147483648,"stages":rows})
    p,pin=archive(tmp_path,files,"cpu-suite",ref)
    assert verify(p,pin)["kind"]=="cpu-suite"
    files["mixed.log"]=b"tamper"
    p,pin=archive(tmp_path,files,"cpu-suite",ref)
    with pytest.raises(ValueError,match="report/log identity"):verify(p,pin)
