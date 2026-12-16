"""Native Phi parent material, original synthetic factors, repeated BF16 vs deferred."""
import argparse
from pathlib import Path
import torch
from vibeweights.esa_deferred import compare,HISTORIES,CHECKPOINTS
from vibeweights.esa_public_cohort import PARENT
from vibeweights.dialogue_learning import require
from audit_esa_factor_route import original,ZIP_SHA,CHILDREN
from probe_esa_native_source import setup,source,bits,license_copy,dump,read,sha
from probe_native_bootstrap_comparison import model_hash,tensor_hash

def run(path,output,cold):
    r,_,factors,receipt=original(path)
    m,t,info,name,module=source(expected=r["source"])
    w=module.weight.detach();before=tensor_hash(w)
    rows=[]
    for j in (0,1):
        a,b=factors[f"left_{j}"],factors["right"]
        c=(w.float()+a@b.T).to(w.dtype).contiguous()
        require(tensor_hash(c)==CHILDREN[j],"exact original one-step child")
        del c
        for history,signs in HISTORIES.items():
            result=compare(bits(w),a.numpy(),b.numpy(),signs,CHECKPOINTS)
            rows.append(dict(case=j,history=history,**result))
    require(tensor_hash(w)==before and model_hash(m)==PARENT,"unchanged native parent")
    result=dict(contract="esa1f-native-deferred-v1",status="COMPLETED",original_audit=receipt,
        source=info,projection=name,rows=rows,training_steps=0,native_forward_calls=0,
        synthetic_factors=True,semantic_evidence=False,admission=False)
    if cold:
        require(result==read(output/"report.json"),"same-host exact material cold readback")
        dump(output/"cold.json",dict(status="COLD_EXACT",report_sha256=sha(output/"report.json"),admission=False))
    else:
        output.mkdir(parents=True,exist_ok=False);license_copy(output,info);dump(output/"report.json",result)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--phase",choices=("run","cold"),required=True)
    p.add_argument("--zip",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    setup();run(a.zip,a.output,a.phase=="cold")
