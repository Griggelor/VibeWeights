"""Verify original dev95 artifact bytes and split losslessly for release limits.

No zip extraction, no neural execution, no compression or delta replacement.
All material members are streamed through SHA256 and checked against both
generation manifests and independent CI pins.
"""
import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path

CHUNK=1024**2
PART=512*1024**2
MAX_ARCHIVE=8*1024**3
MAX_MEMBERS=1100

def require(ok,message):
    if not ok:raise ValueError(message)

def canonical(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()

def stream_hash(f):
    h=hashlib.sha256();n=0
    while b:=f.read(CHUNK):h.update(b);n+=len(b)
    return {"bytes":n,"sha256":h.hexdigest()}

def file_hash(path):
    with Path(path).open("rb") as f:return stream_hash(f)

def safe(name):
    require(type(name) is str and "\\" not in name and ":" not in name
        and all(p not in ("",".","..") for p in name.split("/")),"unsafe member")
    return name

def verify(path,pin):
    expected={"bytes":pin["bytes"],"sha256":pin["outer_sha256"]}
    require(0<expected["bytes"]<=MAX_ARCHIVE and file_hash(path)==expected,"outer archive integrity")
    with zipfile.ZipFile(path) as z:
        names={};dirs=set()
        for row in z.infolist():
            name=safe(row.filename.rstrip("/") if row.is_dir() else row.filename)
            require(name not in names and name not in dirs,"duplicate member")
            require(not (row.external_attr>>16 & 0o170000)==0o120000,"symlink member")
            if row.is_dir():dirs.add(name)
            else:names[name]=row
        require(len(names)<=MAX_MEMBERS and sum(r.file_size for r in names.values())<=MAX_ARCHIVE,"archive bounds")
        def read_json(name,limit=32*1024**2):
            require(name in names and names[name].file_size<=limit,"json member bounds")
            return json.loads(z.read(name))
        report=read_json("report.json")
        require(report["status"]=="COMPLETED" and report["arm"]==pin["arm"] and report["treatment"]==pin["treatment"]
            and report["source_after"]==pin["source_after"] and report["restart_verified"] is True
            and len(report["rounds"])==2,"final report integrity")
        expected_names={"report.json","origin-pins.json","progress.json"}
        read_json("origin-pins.json");read_json("progress.json")
        for cp,rr in zip(pin["checkpoints"],report["rounds"]):
            n=cp["generation"];prefix=f"generation-{n}/";key=prefix+"checkpoint.json"
            env=read_json(key);m=env["manifest"]
            require(m["contract"]=="material-population-checkpoint-v1" and canonical(m)==env["sha256"]==cp["sha256"]
                and m["source"]==cp["source"]==rr["source_after"] and rr["checkpoint_sha256"]==cp["sha256"],"checkpoint identity")
            require(type(m["files"]) is dict and 2<=len(m["files"])<=512,"checkpoint members")
            expected_names.add(key)
            for name,entry in m["files"].items():
                name=prefix+safe(name);expected_names.add(name)
                require(name in names and names[name].file_size==entry["bytes"],"checkpoint member size")
                with z.open(name) as f:actual=stream_hash(f)
                require(actual==entry,"checkpoint member sha")
            generation_report=read_json(prefix+"generation-report.json")
            require(generation_report["status"]=="COMPLETED" and generation_report["source_after"]==cp["source"],"generation report")
        require(set(names)==expected_names,"unexpected archive members")
    return expected

def split_verified(source,output,pin,part_size=PART):
    outer=verify(source,pin)
    require(type(part_size) is int and 1<=part_size<=PART,"part bound")
    output=Path(output);output.mkdir(parents=True,exist_ok=False)
    parts=[];whole=hashlib.sha256();total=0
    with Path(source).open("rb") as f:
        while total<outer["bytes"]:
            name=f"{pin['name']}.zip.part{len(parts):03d}";safe(name)
            p=output/name;h=hashlib.sha256();n=0
            with p.open("xb") as dst:
                while n<part_size and (b:=f.read(min(CHUNK,part_size-n))):
                    dst.write(b);h.update(b);whole.update(b);n+=len(b)
            require(n>0,"source truncated")
            total+=n;parts.append({"name":name,"bytes":n,"sha256":h.hexdigest()})
        require(not f.read(1) and total==outer["bytes"] and whole.hexdigest()==outer["sha256"],"split source changed")
    m={"contract":"material-archive-parts-v1","artifact_id":pin["id"],"archive_name":pin["name"]+".zip",
        "outer":outer,"checkpoints":pin["checkpoints"],"parts":parts}
    manifest=output/(pin["name"]+".parts.json")
    manifest.write_text(json.dumps(m,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    return manifest

def reconstruct(manifest,directory,output,*,expected_sha256):
    m=json.loads(Path(manifest).read_text(encoding="utf-8"))
    require(m["contract"]=="material-archive-parts-v1" and m["outer"]["sha256"]==expected_sha256
            and 1<=len(m["parts"])<=32,"parts manifest")
    h=hashlib.sha256();total=0
    with Path(output).open("xb") as dst:
        for i,row in enumerate(m["parts"]):
            name=safe(row["name"])
            require(name==m["archive_name"]+f".part{i:03d}" and 0<row["bytes"]<=PART,"part order")
            p=Path(directory)/name
            require(file_hash(p)=={"bytes":row["bytes"],"sha256":row["sha256"]},"part integrity")
            with p.open("rb") as f:
                while b:=f.read(CHUNK):dst.write(b);h.update(b);total+=len(b)
    require(total==m["outer"]["bytes"] and h.hexdigest()==expected_sha256,"reconstructed archive integrity")

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="command",required=True)
    s=sub.add_parser("split");s.add_argument("--pins",type=Path,required=True);s.add_argument("--name",required=True)
    s.add_argument("--source",type=Path,required=True);s.add_argument("--output",type=Path,required=True)
    r=sub.add_parser("restore");r.add_argument("--manifest",type=Path,required=True);r.add_argument("--directory",type=Path,required=True)
    r.add_argument("--output",type=Path,required=True);r.add_argument("--sha256",required=True)
    a=p.parse_args()
    if a.command=="split":
        pins=json.loads(a.pins.read_text(encoding="utf-8"));require(pins["contract"]=="material-archive-pins-v1","pins contract")
        selected=[x for x in pins["artifacts"] if x["name"]==a.name];require(len(selected)==1,"pin selection")
        print(split_verified(a.source,a.output,selected[0]).name)
    else:reconstruct(a.manifest,a.directory,a.output,expected_sha256=a.sha256)
    return 0
if __name__=="__main__":raise SystemExit(main())
