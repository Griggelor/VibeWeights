"""Offline archive verifier tests; no GitHub write permissions needed."""
import io
import json
import sys
import zipfile
from pathlib import Path
import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from verify_research_archive import members,verify,sha

def zip_bytes(files):
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w") as z:
        for name,value in files.items():z.writestr(name,value)
    return out.getvalue()

def test_archive_rejects_bad_names_and_digest(tmp_path):
    with pytest.raises(ValueError):members(zip_bytes({"../x":b"a"}))
    p=tmp_path/"archive.zip";p.write_bytes(zip_bytes({"report.json":b'{"status":"COMPLETED"}'}))
    pin={"id":1,"run":2,"inner_sha256":None,"outer_sha256":sha(p.read_bytes()),"members":["report.json"]}
    assert verify(p,pin)["artifact_id"]==1
    with pytest.raises(ValueError,match="digest"):verify(p,{**pin,"outer_sha256":"0"*64})

def test_nested_archive_manifest_is_authenticated(tmp_path):
    report=b'{"status":"COMPLETED"}';files={"report.json":report,"state.sqlite":b"history"}
    manifest={"contract":"evolution-checkpoint-v1","metadata":{"experimental_only":True},
              "members":{k:sha(v) for k,v in files.items()}}
    inner=zip_bytes({**files,"checkpoint.json":json.dumps(manifest)})
    outer=zip_bytes({"report.json":report,"checkpoint.zip":inner,
                     "checkpoint-receipt.json":json.dumps({"sha256":sha(inner),"manifest":manifest})})
    p=tmp_path/"archive.zip";p.write_bytes(outer)
    pin={"id":1,"run":2,"outer_sha256":sha(outer),"inner_sha256":sha(inner)}
    assert verify(p,pin)["checkpoint_sha256"]==sha(inner)
    with pytest.raises(ValueError,match="inner archive digest"):
        verify(p,{**pin,"inner_sha256":"0"*64})
    altered=zip_bytes({**files,"state.sqlite":b"changed","checkpoint.json":json.dumps(manifest)})
    bad=zip_bytes({"report.json":report,"checkpoint.zip":altered,
                   "checkpoint-receipt.json":json.dumps({"sha256":sha(altered),"manifest":manifest})})
    p.write_bytes(bad)
    with pytest.raises(ValueError,match="manifest mismatch"):
        verify(p,{**pin,"outer_sha256":sha(bad),"inner_sha256":sha(altered)})
