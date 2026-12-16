"""Original ESA2a source: read-only scope-overgeneralization attribution.
Retain original gate. No fit, no pooling, no new held claim.
"""
import argparse,json
from pathlib import Path
import torch
from safetensors.torch import load,save_file,load_file
from vibeweights.esa_matched_scope_cohort import PARENT,SPECS,manifest,assess,qualify
from vibeweights.esa_rounding import digest
from vibeweights.esa_first_token_metrics import metrics
from vibeweights.dialogue_learning import require
from audit_esa_matched_scope_sources import read_original,checked_zip
from probe_esa_matched_scope_source import setup,source,bits,evaluate_rows,dump,read,sha,license_copy
from probe_native_bootstrap_comparison import model_hash,tensor_hash
from probe_scoped_causal_learning import prompt

CONTRACT="esa2h-original-scope-overgeneralization-v1"

def first(m,t,module,q):
    p=prompt(t,q["prompt"]);ids=p["input_ids"];captured=[]
    def hook(_m,args):
        require(not captured,"one actual native projection")
        captured.append(args[0][0,-1].detach().cpu().contiguous().clone())
    h=module.register_forward_pre_hook(hook)
    try:
        with torch.inference_mode():
            v=m(input_ids=ids,attention_mask=p["attention_mask"],use_cache=False).logits[0,-1].detach().cpu().contiguous().clone()
    finally:h.remove()
    require(len(captured)==1 and captured[0].shape==(8192,) and v.ndim==1,"actual first prediction shape")
    return tensor_hash(ids),captured[0],v

def run(path,expected):
    rec,fs,orig=read_original("capsule",path,expected)
    require(fs is not None and not rec["qualified"],"exact constructed negative source")
    m,t,info,name,module=source(expected=orig["source"])
    base=module.weight.detach().clone()
    require(digest(bits(base))==rec["parent_material_sha256"],"exact native parent projection")
    a,b=(torch.from_numpy(fs[k]).contiguous() for k in ("left","right"))
    child=load(checked_zip(path,expected)["child.safetensors"])["weight"]
    rebuilt=(base.float()+a@b.T).to(base.dtype).contiguous()
    require(tensor_hash(child)==tensor_hash(rebuilt)==rec["native_child_tensor_sha256"],"exact original reconstructed child")
    p=manifest("capsule")["payload"];s=SPECS["capsule"]
    values=[s["value"],s["opposite"],"unknown"]
    ids=[int(t.encode(v.capitalize()+".",add_special_tokens=False)[0]) for v in values]
    require(len(set(ids))==3,"distinct native candidate tokens")
    rows=[dict(split=split,**q) for split in ("practice","held") for q in p[split]]
    # Include held retention with their single first token, separate from value discrimination.
    arms={};material={};prefixes={}
    for arm in ("parent","merged","factor"):
        h=None
        try:
            if arm=="merged":
                with torch.no_grad():module.weight.copy_(rebuilt)
                require(model_hash(m)==rec["native_child_state_sha256"],"exact original child state")
            elif arm=="factor":
                h=module.register_forward_hook(lambda _m,args,y:(y.float()+(args[0].float()@b)@a.T).to(y.dtype))
            answers=evaluate_rows(m,t,info,p["held"])
            if arm in ("parent","merged"):
                require(answers==orig["arms"]["parent" if arm=="parent" else "child"],"exact original native held receipt")
            by={x["id"]:x for x in answers}
            detail=[]
            for q in rows:
                key=q["split"]+"__"+q["id"];ph,x,v=first(m,t,module,q)
                if arm=="parent":
                    prefixes[key]=ph;material[key+"__input"]=x
                else:
                    require(prefixes[key]==ph and torch.equal(material[key+"__input"],x),"same upstream first prediction activation")
                if q["expected"] in values:ci=values.index(q["expected"]);candidate_ids=ids
                else:ci=0;candidate_ids=[int(t.encode(q["expected"].capitalize()+".",add_special_tokens=False)[0])]
                mv=metrics(v,candidate_ids,ci);out=None
                if q["split"]=="held":
                    out=by[q["id"]]["answer"]
                    require(out["prefix_sha256"]==ph,"exact original native held prefix")
                material[key+"__"+arm+"__logits"]=v
                detail.append(dict(split=q["split"],id=q["id"],kind=q["kind"],expected=q["expected"],
                    prefix_sha256=ph,candidate_ids=candidate_ids,correct_index=ci,metrics=mv,
                    generated_first_token=out["tokens"][0] if out else None,
                    greedy_first_token_agrees=(out["tokens"][0]==mv["global_top_id"]) if out else None))
            arms[arm]=dict(held=answers,first=detail)
        finally:
            if h is not None:h.remove()
            with torch.no_grad():module.weight.copy_(base)
    require(model_hash(m)==PARENT,"unchanged native parent")
    result=dict(contract=CONTRACT,status="COMPLETED",original=rec,source=info,projection=name,arms=arms,
        candidate_values=values,candidate_ids=ids,original_source_gate=orig["source_gate"],
        direct_route_diagnostic=qualify(p["held"],arms["parent"]["held"],arms["factor"]["held"]),
        tensor_sha256={k:tensor_hash(v) for k,v in material.items()},native_generation_calls=27,
        native_first_prediction_calls=54,training_steps=0,held_reused_for_diagnosis=True,
        original_gate_unchanged=True,admission=False,no_pooling=True)
    return result,material

def main():
    p=argparse.ArgumentParser();p.add_argument("--phase",choices=("run","cold"),required=True)
    p.add_argument("--zip",type=Path,required=True);p.add_argument("--sha256",required=True)
    p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    setup();r,m=run(a.zip,a.sha256)
    if a.phase=="cold":
        old=read(a.output/"report.json")
        require(r=={k:v for k,v in old.items() if k!="tensor_file_sha256"},"exact independent first-token diagnostic")
        f=a.output/"logits.safetensors"
        require(sha(f)==old["tensor_file_sha256"],"exact original raw logits file")
        saved=load_file(str(f))
        require(set(saved)==set(m) and all(tensor_hash(saved[k])==tensor_hash(v) for k,v in m.items()),"cold exact native tensors")
        dump(a.output/"cold.json",dict(status="COLD_EXACT",report_sha256=sha(a.output/"report.json"),
            native_generation_calls=27,native_first_prediction_calls=54,admission=False))
    else:
        a.output.mkdir(parents=True,exist_ok=False)
        f=a.output/"logits.safetensors";save_file(m,str(f));r["tensor_file_sha256"]=sha(f)
        license_copy(a.output,r["source"]);dump(a.output/"report.json",r)
if __name__=="__main__":main()
