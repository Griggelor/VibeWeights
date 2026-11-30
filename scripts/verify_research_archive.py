"""Verify exact CI archive bytes and checkpoint member hashes before durable archival.

Standard library only. Never extract untrusted ZIP paths, load weights or execute a checkpoint.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import zipfile

LIMIT=128*1024**2

def sha(data):
    return hashlib.sha256(data).hexdigest()

def members(data, expected=None):
    if len(data)>LIMIT:raise ValueError("archive exceeds limit")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        info=z.infolist();names=[x.filename for x in info]
        if (not names or len(names)>256 or len(names)!=len(set(names))
            or sum(x.file_size for x in info)>LIMIT
            or any(x.is_dir() or "\\" in x.filename or ":" in x.filename
                   or any(p in ("",".","..") for p in x.filename.split("/")) for x in info)
            or (expected is not None and set(names)!=set(expected))):
            raise ValueError("invalid archive members")
        return {x.filename:z.read(x) for x in info}

def verify(path,pin):
    with path.open("rb") as f:raw=f.read(LIMIT+1)
    if len(raw)>LIMIT or sha(raw)!=pin["outer_sha256"]:raise ValueError("outer archive digest mismatch")
    inner=pin["inner_sha256"]
    if inner is None:
        files=members(raw,pin["members"])
    else:
        files=members(raw,{"checkpoint.zip","checkpoint-receipt.json","report.json"})
        if sha(files["checkpoint.zip"])!=inner:raise ValueError("inner archive digest mismatch")
        nested=members(files["checkpoint.zip"])
        manifest=json.loads(nested.pop("checkpoint.json"))
        if (manifest.get("contract")!="evolution-checkpoint-v1"
            or manifest["metadata"].get("experimental_only") is not True
            or manifest["members"]!={k:sha(v) for k,v in nested.items()}
            or json.loads(files["checkpoint-receipt.json"])!={"sha256":inner,"manifest":manifest}
            or nested["report.json"]!=files["report.json"]):
            raise ValueError("checkpoint manifest mismatch")
    report=json.loads(files["report.json"])
    if report["status"]!="COMPLETED":raise ValueError("incomplete experiment")
    return {"name":path.name,"sha256":sha(raw),"bytes":len(raw),"artifact_id":pin["id"],"run":pin["run"],"checkpoint_sha256":inner}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pins",type=Path,required=True)
    parser.add_argument("--directory",type=Path,required=True)
    args=parser.parse_args();pins=json.loads(args.pins.read_text())
    if pins["contract"]!="research-checkpoint-archive-v1" or pins["draft"] is not True:
        raise ValueError("archive pin contract")
    results=[verify(args.directory/p["name"],p) for p in pins["artifacts"]]
    report={"contract":pins["contract"],"tag":pins["tag"],"target":pins["target"],"assets":results}
    out=args.directory/"archive-manifest.json"
    out.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2))
    return 0

if __name__=="__main__":raise SystemExit(main())
