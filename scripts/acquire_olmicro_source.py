"""Download the one exact pinned final Olmicro checkpoint, data only.

Acquisition never imports or downloads model Python code. A later reference
stage uses the exact receipt, local files and separately pinned Git code.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path
from huggingface_hub import HfApi,snapshot_download

MODEL="allenai/olmicro-275m-base"
MAX_BYTES=2*1024**3
HEX40=re.compile(r"[0-9a-f]{40}")
HEX64=re.compile(r"[0-9a-f]{64}")
WEIGHTS=re.compile(r"model(?:-\d{5}-of-\d{5})?\.safetensors")
DATA={"config.json","model.safetensors.index.json","tokenizer.json","tokenizer_config.json",
      "special_tokens_map.json","LICENSE","README.md","generation_config.json"}

def hashes(path):
    p=Path(path);size=p.stat().st_size
    sha=hashlib.sha256();git=hashlib.sha1(f"blob {size}\0".encode())
    with p.open("rb") as f:
        while b:=f.read(1024**2):sha.update(b);git.update(b)
    return {"bytes":size,"sha256":sha.hexdigest(),"git_blob":git.hexdigest()}

def acquire(root,revision=None,*,pins):
    if pins["contract"]!="olmicro-source-pins-v1" or pins["model"]!=MODEL or pins["license"]!="apache-2.0":
        raise ValueError("model pin contract")
    if revision is not None and revision!=pins["revision"]:raise ValueError("only pinned final checkpoint allowed")
    revision=pins["revision"]
    root=Path(root);root.mkdir(parents=True,exist_ok=False)
    if revision is not None and not HEX40.fullmatch(revision):raise ValueError("fixed revision required")
    # Use only the exact previously verified model revision.
    api=HfApi();info=api.model_info(MODEL,revision=revision,files_metadata=True)
    sha=info.sha
    if not isinstance(sha,str) or not HEX40.fullmatch(sha) or revision is not None and revision!=sha:
        raise ValueError("model commit identity")
    license_name=getattr(info.card_data,"license",None)
    if license_name!="apache-2.0":raise ValueError("model license metadata")
    selected={s.rfilename:s for s in info.siblings if s.rfilename in DATA or WEIGHTS.fullmatch(s.rfilename)}
    if "config.json" not in selected or not any(WEIGHTS.fullmatch(k) for k in selected):
        raise ValueError("missing model weights")
    if len(selected)>32 or any(type(s.size) is not int or s.size<=0 for s in selected.values()) or sum(s.size for s in selected.values())>MAX_BYTES:
        raise ValueError("model download bounds")
    snap=Path(snapshot_download(MODEL,revision=sha,allow_patterns=sorted(selected),local_dir=root/"model"))
    files={}
    for name,s in sorted(selected.items()):
        p=snap/name
        if not p.is_file():raise ValueError("missing data file")
        got=hashes(p)
        if got["bytes"]!=s.size:raise ValueError("source size")
        if s.lfs is not None:
            pin=s.lfs.sha256
            if not HEX64.fullmatch(pin) or got["sha256"]!=pin:raise ValueError("source LFS SHA")
        elif not s.blob_id or got["git_blob"]!=s.blob_id:
            raise ValueError("source git blob")
        files[name]=got
    if files!=pins["files"]:raise ValueError("model files differ from recorded reference pins")
    config=json.loads((snap/"config.json").read_text())
    layers=config.get("layer_types")
    if (config.get("model_type")!="olmicro" or config.get("num_hidden_layers")!=10
        or config.get("hidden_size")!=640 or config.get("vocab_size")!=100352
        or layers!=["linear_attention"]*4+["full_attention"]+["linear_attention"]*4+["full_attention"]):
        raise ValueError("unexpected 275M architecture; inspect config before execution")
    if "model.safetensors.index.json" in files:
        idx=json.loads((snap/"model.safetensors.index.json").read_text())
        if set(idx["weight_map"].values())!={k for k in files if WEIGHTS.fullmatch(k)}:
            raise ValueError("sharded weight map")
    elif {k for k in files if WEIGHTS.fullmatch(k)}!={"model.safetensors"}:
        raise ValueError("unindexed model")
    receipt={"status":"PINNED_DATA","model":MODEL,"revision":sha,"license":license_name,
             "discovery":False,"files":files,"config":config}
    (root/"source-receipt.json").write_text(json.dumps(receipt,sort_keys=True,indent=2)+"\n")
    print(json.dumps({"model":MODEL,"revision":sha,"files":files,"architecture":layers},indent=2))

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,required=True)
    p.add_argument("--revision",default=None);p.add_argument("--pins",type=Path,required=True)
    a=p.parse_args();acquire(a.output,a.revision,pins=json.loads(a.pins.read_text()))
