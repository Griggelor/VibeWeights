"""Synthetic exact-byte archive split and restore; no network or large data."""
import json
import sys
import zipfile
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from archive_material_snapshots import canonical,file_hash,split_verified,reconstruct,verify

def fixture(tmp_path):
    p=tmp_path/"source.zip";pin={"id":1,"name":"material-test","arm":"recall_training","treatment":"mutation","checkpoints":[]}
    rows=[]
    with zipfile.ZipFile(p,"w") as z:
        for n in (1,2):
            state={"episode_count":n};prefix=f"generation-{n}/"
            files={"population.sqlite":b"dummy sqlite","generation-report.json":json.dumps({"status":"COMPLETED","source_after":state}).encode()}
            import hashlib
            m={"contract":"material-population-checkpoint-v1","source":state,"files":{}}
            for k,v in files.items():
                z.writestr(prefix+k,v);m["files"][k]={"bytes":len(v),"sha256":hashlib.sha256(v).hexdigest()}
            sha=canonical(m);z.writestr(prefix+"checkpoint.json",json.dumps({"manifest":m,"sha256":sha}))
            pin["checkpoints"].append({"generation":n,"sha256":sha,"source":state})
            rows.append({"checkpoint_sha256":sha,"source_after":state})
        pin["source_after"]=state
        z.writestr("origin-pins.json","{}");z.writestr("progress.json","{}")
        z.writestr("report.json",json.dumps({"status":"COMPLETED","arm":pin["arm"],"treatment":pin["treatment"],
            "source_after":state,"restart_verified":True,"rounds":rows}))
    h=file_hash(p);pin.update(bytes=h["bytes"],outer_sha256=h["sha256"])
    return p,pin

def test_parts(tmp_path):
    p,pin=fixture(tmp_path);out=tmp_path/"parts"
    manifest=split_verified(p,out,pin,part_size=256)
    reconstructed=tmp_path/"restore.zip"
    reconstruct(manifest,out,reconstructed,expected_sha256=pin["outer_sha256"])
    assert reconstructed.read_bytes()==p.read_bytes()
    m=json.loads(manifest.read_text());(out/m["parts"][0]["name"]).write_bytes(b"bad")
    with pytest.raises(ValueError,match="part integrity"):
        reconstruct(manifest,out,tmp_path/"bad.zip",expected_sha256=pin["outer_sha256"])
    with pytest.raises(ValueError,match="outer archive integrity"):
        verify(p,{**pin,"outer_sha256":"0"*64})
    bad={**pin,"checkpoints":[{**pin["checkpoints"][0],"sha256":"0"*64},pin["checkpoints"][1]]}
    with pytest.raises(ValueError,match="checkpoint identity"):verify(p,bad)
