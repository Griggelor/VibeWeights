"""Exact FSA1 artifact, no model loading or new native work."""
import argparse,hashlib,json,zipfile
from pathlib import Path
import numpy as np
import torch
from safetensors.torch import load
from vibeweights.fsa_reference import conditional_gram,kl
from vibeweights.fsa_calibration_audit import coverage,quadratic

PIN="afeb835560bd3ea2fede86721aaa7714260608ba676278439e776a710f41ff25"
REPORT="2e99f79b1ca918fae2d7af77cb2f77f01fad35be99e52e4eff2c8c06b1e2fa73"
def sha(b):return hashlib.sha256(b).hexdigest()
def tensor_hash(t):
    t=t.detach().contiguous().cpu()
    h=hashlib.sha256();h.update(str(t.dtype).encode());h.update(json.dumps(list(t.shape)).encode());h.update(memoryview(t.reshape(-1).view(torch.uint8).numpy()))
    return h.hexdigest()
def require(ok,msg):
    if not ok:raise ValueError(msg)
def review(path):
    require(path.stat().st_size<256*1024**2 and sha(path.read_bytes())==PIN,"exact original ZIP")
    with zipfile.ZipFile(path) as z:
        require(len(z.namelist())==5 and set(z.namelist())=={"LICENSE","NOTICE.md","cold.json","report.json","tensors.safetensors"} and sum(x.file_size for x in z.infolist())<256*1024**2 and z.testzip() is None,"exact original ZIP coverage")
        rb=z.read("report.json");r=json.loads(rb);c=json.loads(z.read("cold.json"));tb=z.read("tensors.safetensors")
        require(sha(rb)==REPORT==c["report_sha256"] and c["status"]=="COLD_EXACT" and r["status"]=="COMPLETED" and r["synthetic_only"] and not r["admission"],"exact original contract")
        require(sha(tb)==r["tensor_file_sha256"],"exact tensor file")
        require(all(sha(z.read(k))==r["source"]["files"][k] for k in ("LICENSE","NOTICE.md")),"exact original license")
    t=load(tb)
    require({k:tensor_hash(v) for k,v in t.items()}==r["tensor_sha256"],"exact original tensor identities")
    grams={}
    for split in ("calibration","validation"):
        for i in range(3):
            k=f"{split}_{i}";grams[k]=conditional_gram(t[k+"__tail_logits"].numpy(),t[k+"__jacobian"].numpy())
    cov=coverage([grams[f"calibration_{i}"] for i in range(3)],[grams[f"validation_{i}"] for i in range(3)])
    rows=[];max_error=0.
    require(len(r["rows"])==30 and len({(x["prefix"],x["case"]) for x in r["rows"]})==30,"complete original rows")
    for x in r["rows"]:
        k=x["prefix"];i=x["case"];c=np.array(x["coefficients"]);z=t[k+"__tail_logits"].numpy();native=t[k+"__logits"].float().numpy()
        explicit=kl(z,t[k+"__tail_"+str(i)].numpy())
        factor=kl(native,t[k+"__factor_"+str(i)].float().numpy())
        merged=kl(native,t[k+"__merged_"+str(i)].float().numpy())
        for a,b in ((explicit,x["explicit_tail_kl"]),(factor,x["native_factor_kl"]),(merged,x["native_merged_kl"])):
            max_error=max(max_error,abs(a-b));require(abs(a-b)<=1e-12,"independent KL tolerance")
        require(np.allclose(grams[k],x["gram"],atol=1e-14,rtol=1e-10),"independent Gram tolerance")
        q=quadratic(grams[k],c)
        rows.append(dict(prefix=k,case=i,split=x["split"],coefficients=x["coefficients"],explicit=explicit,factor=factor,merged=merged,
            actual_quadratic=q,predictions={name:quadratic(np.array(v["gram"]),c) for name,v in cov.items()},
            factor_over_explicit=factor/explicit if explicit>0 else None,merged_over_explicit=merged/explicit if explicit>0 else None,
            intended=x["intended_relative_change"],realized=x["realized_relative_change"]))
    return dict(contract="fsa1b-original-calibration-audit-v1",status="COMPLETED",original_sha256=PIN,original_report_sha256=REPORT,
        exact_tensor_identities=len(t),max_kl_error=max_error,coverage=cov,rows=rows,retrospective_only=True,
        no_new_native_calls=True,no_selected_regularizer=True,no_semantic_qualification=True,admission=False)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--zip",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    a.output.write_text(json.dumps(review(a.zip),sort_keys=True,indent=2,allow_nan=False),encoding="utf-8")
