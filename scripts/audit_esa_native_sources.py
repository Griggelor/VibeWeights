"""Read-only, exact original source artifact receipt verification.
No pooling from unqualified, missing, mutated or unauthorized sources.
"""
import hashlib
import io
import json
from pathlib import Path
import zipfile
import numpy as np
from vibeweights.esa_public_cohort import PARENT,TASKS,manifest,validate_manifest,assess,qualify
from vibeweights.esa_rounding import digest
from vibeweights.esa_material_plan import build_plan

CONTRACT="esa1-native-public-source-v1"
REVISION="cfbefacb99257ffa30c83adab238a50856ac3083"
ALLOWED={"LICENSE","NOTICE.md","manifest.json","report.json","cold.json",
         "anchors.json","factors.safetensors","child.safetensors"}

def sha(b):return hashlib.sha256(b).hexdigest()

def checked_zip(path,expected):
    raw=Path(path).read_bytes()
    if sha(raw)!=expected:raise ValueError("original ZIP SHA256 mismatch")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist()
        if len(names)!=len(set(names)) or not set(names)<=ALLOWED:
            raise ValueError("unexpected/duplicate original artifact member")
        if sum(x.file_size for x in z.infolist())>100*1024*1024:
            raise ValueError("artifact too large")
        for x in z.infolist():
            if x.filename.endswith(".json") and x.file_size>4*1024*1024:
                raise ValueError("receipt too large")
        if z.testzip() is not None:raise ValueError("bad original ZIP CRC")
        return {name:z.read(name) for name in names}

def _validate_rows(rows,receipts):
    if not isinstance(receipts,list) or [r["id"] for r in rows]!=[x["id"] for x in receipts]:
        raise ValueError("original row coverage mismatch")
    for row,r in zip(rows,receipts):
        a=r["answer"]
        if (not isinstance(a["tokens"],list) or not 1<=len(a["tokens"])<=32
                or type(a["terminated"]) is not bool or not isinstance(a["text"],str)
                or type(a["prefix_sha256"]) is not str or len(a["prefix_sha256"])!=64
                or r["assessment"]!=assess(row,a)):
            raise ValueError("original answer assessment mismatch")

def validate_report(task,mat,r,cold,report_sha):
    p=validate_manifest(mat,task)
    if (r.get("contract")!=CONTRACT or r.get("task")!=task
        or r.get("manifest_sha256")!=mat["sha256"] or r.get("admission") is not False
        or r.get("historical_private_material") is not False
        or r.get("source",{}).get("repo")!="microsoft/Phi-4-mini-instruct"
        or r["source"].get("revision")!=REVISION or r["source"].get("state_sha256")!=PARENT
        or r.get("projection")!="model.layers.31.mlp.down_proj.weight"
        or cold.get("report_sha256")!=report_sha or cold.get("admission") is not False):
        raise ValueError("source receipt identity mismatch")
    _validate_rows(p["preflight"],r["explicit"])
    anchor=r.get("anchor_attempts",[])
    if [x["task"]["id"] for x in anchor]!=["anchor-symbol","anchor-addition","anchor-unknown","anchor-scope"]:
        raise ValueError("original rehearsal anchor coverage")
    preflight=all(x["assessment"]["verified"] for x in r["explicit"]+anchor)
    status=r.get("status")
    if status in ("PREFLIGHT_REFUSED","PROBE_REFUSED"):
        if (r.get("training_steps")!=0 or r.get("source_qualified") is not False
                or cold.get("status")!="NO_CHILD_REFUSED"):
            raise ValueError("refusal identity mismatch")
        if status=="PREFLIGHT_REFUSED" and preflight:raise ValueError("refusal without failed preflight")
        if status=="PROBE_REFUSED" and (not preflight or r.get("construction",{}).get("probe",{}).get("passed") is not False):
            raise ValueError("probe refusal identity mismatch")
        return False
    if status not in ("SOURCE_QUALIFIED","SOURCE_NOT_QUALIFIED"):
        raise ValueError("incomplete or unexpected source state")
    rec=r["construction"]
    if (not preflight or r.get("training_steps")!=16 or rec.get("steps")!=16
        or rec.get("rank")!=4 or rec.get("relative_cap")!=.03
        or rec.get("parent_state_sha256")!=PARENT or rec.get("status")!="CONSTRUCTED"
        or rec.get("probe",{}).get("passed") is not True or r.get("frozen_before_held") is not True
        or cold.get("status")!="COLD_EXACT" or cold.get("native_calls")!=18):
        raise ValueError("incomplete source construction/cold evidence")
    for arm in ("parent","child"):_validate_rows(p["held"],r["arms"][arm])
    if [x["answer"]["prefix_sha256"] for x in r["arms"]["parent"]]!=[x["answer"]["prefix_sha256"] for x in r["arms"]["child"]]:
        raise ValueError("unmatched held prefixes")
    result=qualify(p["held"],r["arms"]["parent"],r["arms"]["child"])
    if (r.get("source_gate")!=result or r.get("source_qualified") is not result["qualified"]
        or cold.get("source_qualified") is not result["qualified"]
        or (status=="SOURCE_QUALIFIED")!=result["qualified"]):
        raise ValueError("source gate disagrees with original raw answers")
    return result["qualified"]

def _native_tensor_hash(t):
    import torch
    a=t.detach().contiguous().cpu()
    h=hashlib.sha256();h.update(str(a.dtype).encode());h.update(json.dumps(list(a.shape)).encode())
    h.update(memoryview(a.reshape(-1).view(torch.uint8).numpy()))
    return h.hexdigest()

def read_original(task,path,expected):
    data=checked_zip(path,expected)
    required={"LICENSE","manifest.json","report.json","cold.json"}
    if not required<=set(data):raise ValueError("missing original source receipt")
    mat,r,cold=(json.loads(data[k]) for k in ("manifest.json","report.json","cold.json"))
    report_sha=sha(data["report.json"]);qualified=validate_report(task,mat,r,cold,report_sha)
    files=r["source"]["files"]
    if sha(data["LICENSE"])!=files.get("LICENSE") or b"MIT License" not in data["LICENSE"]:
        raise ValueError("missing exact native license")
    if "NOTICE.md" in files and ("NOTICE.md" not in data or sha(data["NOTICE.md"])!=files["NOTICE.md"]):
        raise ValueError("missing exact native notice")
    record=dict(task=task,qualified=qualified,status=r["status"],zip_sha256=expected,
                report_sha256=report_sha,parent_sha256=PARENT,grant_sha256=mat["sha256"])
    if r["status"] in ("PREFLIGHT_REFUSED","PROBE_REFUSED"):
        if {"child.safetensors","factors.safetensors"}&set(data):raise ValueError("refusal has material")
        return record,None,r
    import torch
    from safetensors.torch import load
    rec=r["construction"]
    f=data["factors.safetensors"];c=data["child.safetensors"]
    if sha(f)!=r["factor_file_sha256"] or sha(c)!=rec["weight_file_sha256"]:
        raise ValueError("original source file digest mismatch")
    fs=load(f);cw=load(c)
    if (set(fs)!={"left","right"} or set(cw)!={"weight"}
        or fs["left"].dtype!=torch.float32 or fs["right"].dtype!=torch.float32
        or tuple(fs["left"].shape)!=(3072,4) or tuple(fs["right"].shape)!=(8192,4)
        or cw["weight"].dtype!=torch.bfloat16 or tuple(cw["weight"].shape)!=(3072,8192)
        or not all(bool(torch.isfinite(x).all()) for x in [*fs.values(),cw["weight"]])
        or {k:_native_tensor_hash(v) for k,v in fs.items()}!=r["factor_tensor_sha256"]
        or _native_tensor_hash(cw["weight"])!=rec["weight_tensor_sha256"]):
        raise ValueError("original source tensor identity mismatch")
    factors={k:v.numpy().copy() for k,v in fs.items()}
    rr=r["rounding_audit"];fi={k:digest(v) for k,v in factors.items()}
    if (fi["left"]!=rr["factor_a_sha256"] or fi["right"]!=rr["factor_b_sha256"]
        or digest(cw["weight"].contiguous().view(torch.int16).numpy().view(np.uint16))!=rr["child_sha256"]):
        raise ValueError("source rounding receipt disagrees with exact material")
    record.update(parent_material_sha256=rr["parent_sha256"],factor_identity=fi,
                  native_child_tensor_sha256=rec["weight_tensor_sha256"],native_child_state_sha256=rec["state_sha256"])
    return record,factors,r

def main():
    import argparse
    from safetensors.numpy import save_file
    p=argparse.ArgumentParser()
    for task in TASKS:
        p.add_argument("--"+task,type=Path,required=True)
        p.add_argument("--"+task+"-sha256",required=True)
    p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False)
    results={t:read_original(t,getattr(a,t),getattr(a,t+"_sha256")) for t in TASKS}
    records={t:x[0] for t,x in results.items()}
    if not all(x["qualified"] for x in records.values()):
        (a.output/"refusal.json").write_text(json.dumps(dict(status="SOURCE_BLOCKED",records=records,
            native_semantic_evidence=False,admission=False),sort_keys=True,indent=2)+"\n")
        return
    if results[TASKS[0]][2]["source"]!=results[TASKS[1]][2]["source"]:
        raise ValueError("different exact pinned source model receipts")
    plan,arrays=build_plan(records,{t:x[1] for t,x in results.items()})
    save_file(arrays,str(a.output/"snapshots.safetensors"))
    (a.output/"plan.json").write_text(json.dumps(plan,sort_keys=True,indent=2,allow_nan=False)+"\n")

if __name__=="__main__":main()
