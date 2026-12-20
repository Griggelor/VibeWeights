"""Child process for one PT02 operation. No test targets are loaded by this script."""
from pathlib import Path
from hashlib import sha256
import json
import sys
from pt02_data import check, encode, load, FAMILIES
from pt02_score import PARENT
from pt02_preflight import ask
from learn_pt02 import train, ARMS
from probe_native_bootstrap_comparison import load_candidate, model_hash, tensor_hash
from probe_native_private_observation_reception import setup

DATA=Path("cohort")
OUT=Path("result")


def measure(model,tok,info,stage,arm,loader=load):
    import torch
    from safetensors.torch import load_file
    from probe_qualified_ledger_native_offspring import projection
    check(stage in ("practice","development","calibration","final"),"phase")
    check(arm in ("parent",*ARMS),"arm")
    state=PARENT
    if arm!="parent":
        rec=json.loads((OUT/"training.json").read_bytes())["arms"][arm]
        file=OUT/(arm+".safetensors")
        check(sha256(file.read_bytes()).hexdigest()==rec["weight_file_sha256"],"saved projection")
        name,mod=projection(model)
        w=load_file(str(file))["weight"]
        check(name==rec["projection"] and w.dtype==mod.weight.dtype and
              tensor_hash(w)==rec["weight_tensor_sha256"],"tensor")
        delta=OUT/(arm+"-delta.safetensors")
        check(sha256(delta.read_bytes()).hexdigest()==rec["delta_sha256"],"saved delta")
        check(torch.equal((mod.weight.detach().float()+load_file(str(delta))["delta"]).to(w.dtype),w),
              "independent reconstruction")
        with torch.no_grad():
            mod.weight.copy_(w)
        state=rec["state_sha256"]
    check(model_hash(model)==state,"measured state")
    cache,rows={},{}
    for f in FAMILIES:
        rows[f]=[]
        for q in loader(DATA,f+"-"+stage+"-questions"):
            text=q["question"]
            if text not in cache:
                cache[text]=ask(model,tok,info,[dict(role="user",content=text)])
            rows[f].append(dict(key=q["key"],question=text,answer=cache[text]))
    check(model_hash(model)==state and len(cache)==24,"immutable model or question count")
    return dict(stage=stage,arm=arm,state=state,rows=rows,native_calls=len(cache),admission=False)


def main(phase,*params,loader=load):
    setup()
    if phase=="download":
        load_candidate("phi")
        return
    expected=json.loads((DATA/"source.json").read_bytes())
    model,tok,info=load_candidate("phi",offline=True,expected=expected)
    check(model_hash(model)==PARENT,"parent")
    if phase=="train":
        raw=(DATA/"lessons.json").read_bytes()
        check(sha256(raw).hexdigest()==params[0],"training payload")
        train(model,tok,info,json.loads(raw),OUT)
        return
    check(phase in ("measure","cold"),"operation")
    stage,arm=params
    path=OUT/(stage+"-"+arm+".json")
    answer=encode(measure(model,tok,info,stage,arm,loader))
    if phase=="measure":
        check(not path.exists(),"one measurement")
        path.write_bytes(answer)
    else:
        check(path.read_bytes()==answer,"cold exact")
        (OUT/(path.stem+"-cold.json")).write_bytes(encode(dict(status="COLD_EXACT",
            report_sha256=sha256(answer).hexdigest())))


if __name__=="__main__":
    main(*sys.argv[1:])
