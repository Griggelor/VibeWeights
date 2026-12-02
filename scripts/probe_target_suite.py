"""Reproducible sequential target-device suite; never installs or falls back.

Run from an existing compatible project environment. Exact input files are
supplied explicitly, and existing probes perform their own material checks.
Each child has an isolated process, bounded duration, and durable report/log.
"""
import argparse
import hashlib
import json
import platform
import subprocess
import sys
import time
from pathlib import Path

REFERENCE_SHA="9ed90a1ac3915e8120b2ec6eab3b07d48344d6163fd4d30c1b45cba0f3cb451e"
MATERIAL_SHA="7da5cf3f2b39449c69b942a2b5871bebf2b8f623d249af05b5f7ee55309606d3"

def sha(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        while chunk:=f.read(1024**2):h.update(chunk)
    return h.hexdigest()

def validate_reference(root):
    root=Path(root)
    p=root/"reference.safetensors"
    meta=root/"reference.json"
    if (not p.is_file() or p.is_symlink() or p.stat().st_size>64*1024**2 or not meta.is_file()
        or meta.is_symlink() or meta.stat().st_size>65536):
        raise ValueError("pinned Olmicro reference files required")
    if sha(p)!=REFERENCE_SHA or json.loads(meta.read_text(encoding="utf-8"))["reference_sha256"]!=REFERENCE_SHA:
        raise ValueError("pinned Olmicro reference digest mismatch")

def plan(repo,out,device,budget,data,pins,wsp,reference,windows):
    scripts=repo/"scripts"
    common=["--device",device]
    win=["--require-windows"] if windows else []
    paths={
        "operators":out/"operators.json",
        "wsp":out/"wsp"/"report.json",
        "qwen":out/"qwen"/"report.json",
        "olmicro":out/"olmicro"/"report.json",
        "mixed":out/"mixed"/"report.json"}
    args={
        "operators":["probe_native_device.py",*common,*win,"--output",str(paths["operators"])],
        "wsp":["probe_looped_wsp.py",*common,"--source",str(wsp),"--output",str(paths["wsp"].parent)],
        "qwen":["probe_blind_shared_blocks.py","--download-pinned-qwen3",*common,"--output",str(paths["qwen"].parent)],
        "olmicro":["probe_olmicro_native.py","--mode","native",*common,"--data",str(data),
                   "--reference",str(reference),"--output",str(paths["olmicro"].parent)],
        "mixed":["probe_native_population_device.py",*common,*win,"--budget-bytes",str(budget),
                 "--olmicro-data",str(data),"--olmicro-pins",str(pins),"--wsp-source",str(wsp),
                 "--output",str(paths["mixed"].parent)]}
    return [(name,[sys.executable,str(scripts/argv[0]),*argv[1:]],paths[name]) for name,argv in args.items()]

def verify(name,r,device,budget):
    if name=="operators":
        return (r.get("status")=="PASS" and r.get("resolved_device")==device
            and set(r.get("checks",{}))=={"embedding_linear_fp32","causal_attention_fp32","recurrent_conv_fp32","sparse_accumulation_fp64"}
            and all(v.get("status")=="PASS" and v.get("actual_device")==device for v in r["checks"].values()))
    if r.get("status")!="COMPLETED" or r.get("device")!=device:return False
    if name=="wsp":
        return (r.get("backend")=="torch" and r.get("passed")==161 and r.get("comparisons")==168
            and r.get("cache_budget_refusals")==1 and type(r.get("max_cache_payload_bytes")) is int
            and r["max_cache_payload_bytes"]>0)
    if name=="qwen":
        return (r.get("passed") is True and r.get("retained_exact") is True
            and r.get("reloaded_exact") is True and r.get("segment_exact") is True
            and r.get("readout_reload_exact") is True and r.get("mask_budget_refusals")==3
            and r.get("final_trim",{}).get("after_bytes")==0)
    if name=="olmicro":
        return (r.get("comparisons")==148 and r.get("material_sha256")==MATERIAL_SHA
            and r.get("reference_sha256")==REFERENCE_SHA and r.get("state_budget_refusals")==6
            and len(r.get("transition_payload_bytes",[]))==6)
    if name=="mixed":
        return (r.get("budget_bytes")==budget and type(r.get("required_bytes")) is int
            and 0<r["required_bytes"]<=budget and r.get("budget_rejected_without_allocation") is True
            and r.get("same_device_replay") is True and r.get("independent_wsp_oracle") is True
            and r.get("insufficient_work_rejected") is True
            and r.get("native_work_budget",{}).get("owners")==["o0","q0","q1","w0"]
            and r.get("insufficient_buffer_rejected") is True
            and r.get("native_buffer_budget",{}).get("owners")==["o0","q0","q1","w0"]
            and verify_memory(r.get("scoped_memory",{}),device))
    raise ValueError("unknown probe")

def verify_memory(r,device):
    names=["initial_admission_and_inference","release_owned_weights","cold_weight_preparation","budgeted_warm_inference"]
    if r.get("contract")!="scoped-native-memory-v1" or r.get("device")!=device:return False
    rows=r.get("phases",[])
    if [v.get("name") for v in rows]!=names:return False
    for v in rows:
        if not isinstance(v.get("elapsed_seconds"),(int,float)) or v["elapsed_seconds"]<0:return False
        for key in ("host_before","host_after"):
            h=v.get(key,{})
            if h.get("source")=="unsupported" or type(h.get("process_resident_bytes")) is not int or h["process_resident_bytes"]<=0:return False
        if device=="cpu":
            if v.get("allocator_before") is not None or v.get("allocator_after") is not None:return False
        else:
            for key in ("allocator_before","allocator_after"):
                h=v.get(key)
                if type(h) is not dict or any(type(h.get(k)) is not int or h[k]<0 for k in ("allocated_bytes","reserved_bytes","peak_allocated_bytes","peak_reserved_bytes","backend_reported_free_bytes","backend_reported_total_bytes")):return False
            if any(type(v.get(k)) is not int or v[k]<0 for k in ("peak_additional_allocated_bytes","peak_additional_reserved_bytes")):return False
    return True

def execute(repo,out,stages,device,budget,timeout):
    results=[]
    for name,argv,path in stages:
        logfile=out/(name+".log")
        row={"name":name,"status":"FAIL","log":logfile.name,"report":str(path.relative_to(out))}
        start=time.monotonic()
        try:
            with logfile.open("wb") as stream:
                proc=subprocess.run(argv,cwd=repo,stdout=stream,stderr=subprocess.STDOUT,timeout=timeout,check=False)
            row["returncode"]=proc.returncode
            if proc.returncode!=0:raise RuntimeError("child exited nonzero")
            if not path.is_file() or path.is_symlink() or path.stat().st_size>32*1024**2:
                raise RuntimeError("missing or oversized child report")
            r=json.loads(path.read_text(encoding="utf-8"))
            if not verify(name,r,device,budget):raise RuntimeError("child report contract failed")
            row["report_sha256"]=sha(path);row["status"]="PASS"
        except (OSError,ValueError,RuntimeError,KeyError,TypeError,subprocess.TimeoutExpired) as exc:
            row["error"]=f"{type(exc).__name__}: {exc}"
        row["elapsed_seconds"]=time.monotonic()-start
        if logfile.is_file():row["log_sha256"]=sha(logfile)
        results.append(row)
        print(name+": "+row["status"],flush=True)
        if row["status"]!="PASS":break
    return results

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--device",required=True,help="cpu or explicit cuda:N (HIP uses torch.cuda)")
    p.add_argument("--require-windows",action="store_true")
    p.add_argument("--budget-bytes",type=int,required=True)
    p.add_argument("--timeout-seconds",type=int,default=1200)
    p.add_argument("--olmicro-data",type=Path,required=True)
    p.add_argument("--olmicro-reference",type=Path,required=True)
    p.add_argument("--wsp-source",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    if not 0<a.budget_bytes<2**63 or not 1<=a.timeout_seconds<=7200:p.error("explicit positive budget / bounded timeout required")
    import re
    if a.device!="cpu" and not re.fullmatch(r"cuda:(0|[1-9][0-9]*)",a.device):p.error("explicit cpu or cuda:N required")
    repo=Path(__file__).resolve().parents[1]
    out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    report={"contract":"target-device-suite-v1","status":"FAIL","device":a.device,
        "platform":platform.platform(),"python":sys.version.split()[0],"budget_bytes":a.budget_bytes,
        "timeout_seconds_per_probe":a.timeout_seconds,"reference_sha256":REFERENCE_SHA,
        "scope":"sequential technical probes; no physical VRAM/UMA, peak, throughput or competence acceptance","stages":[]}
    try:
        if a.require_windows and platform.system()!="Windows":raise RuntimeError("Windows required")
        reference=a.olmicro_reference.resolve();validate_reference(reference)
        stages=plan(repo,out,a.device,a.budget_bytes,a.olmicro_data.resolve(),repo/"evidence/olmicro-275m-source-pins.json",
                    a.wsp_source.resolve(),reference,a.require_windows)
        report["stages"]=execute(repo,out,stages,a.device,a.budget_bytes,a.timeout_seconds)
        if len(report["stages"])==len(stages) and all(s["status"]=="PASS" for s in report["stages"]):
            report["status"]="PASS"
    except (OSError,ValueError,RuntimeError,KeyError,TypeError) as exc:
        report["error"]=f"{type(exc).__name__}: {exc}"
    (out/"suite.json").write_text(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2,sort_keys=True,allow_nan=False))
    return 0 if report["status"]=="PASS" else 1

if __name__=="__main__":raise SystemExit(main())
