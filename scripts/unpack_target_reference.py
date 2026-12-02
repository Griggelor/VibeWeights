"""Verify and unpack only the exact durable reference ZIP, never arbitrary members."""
import argparse
import json
from pathlib import Path
from verify_target_reference_archive import verify
from verify_research_archive import members

def unpack(archive,out,pins):
    pin=next(p for p in pins["artifacts"] if p["kind"]=="olmicro-reference")
    verify(archive,pin)
    # Verify the same bytes actually written, avoiding a second unchecked read.
    from verify_research_archive import sha
    with archive.open("rb") as f:raw=f.read(pin["bytes"]+1)
    if len(raw)!=pin["bytes"] or sha(raw)!=pin["outer_sha256"]:raise ValueError("reference changed")
    files=members(raw,{"reference.json","reference.safetensors"})
    out.mkdir(parents=True,exist_ok=False)
    for name,value in files.items():(out/name).write_bytes(value)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--archive",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    pins=json.loads((Path(__file__).resolve().parents[1]/"evidence/research-checkpoint-archive-target-reference-dev118-pins.json").read_text(encoding="utf-8"))
    unpack(a.archive,a.output,pins)
    print("Verified original reference extracted");return 0

if __name__=="__main__":raise SystemExit(main())
