"""Export and cold restore a complete two-layer Granite MoE prefix.

Preserve internal routing, packed expert tensors, embeddings and positions.
No arbitrary expert slice or claim of autonomous VibeWeights expert routing.
"""
import argparse
import copy
import gc
import json
from pathlib import Path
import torch
from huggingface_hub import snapshot_download
from safetensors.torch import save_file,load_file
from transformers import AutoConfig,AutoModel,AutoModelForCausalLM,AutoTokenizer
from probe_bootstrap_family_comparison import model_hash,tensor_hash,write
from probe_real_language_baselines import sha_file

MODEL="ibm-granite/granite-3.1-1b-a400m-instruct"
REV="0da7a48b0276d500ce5922fd2b33944091fc6c09"
WEIGHTS="ac02591061f1344027a7e7b11dbb4143f75f166c47dc09b742f5de3ab1dde1d1"
SOURCE_STATE="e8edfc056943de659ae586edf5dee86e958a8ef136bbc2663881a8404abc57f3"
CUT=2
TEXTS=("An engineer checked the instruments before starting.",
       "Die Gärtnerin schloss das Tor hinter sich.",
       "If the alarm is inactive, keep the valve closed.",
       "Neither option is required; the choice is open.")

def tensors(obj):
    if isinstance(obj,torch.Tensor):
        return [obj]
    if isinstance(obj,(list,tuple)):
        return [x for item in obj for x in tensors(item)]
    if isinstance(obj,dict):
        return [x for k in sorted(obj) for x in tensors(obj[k])]
    return []

def capture(model,inputs,*,reference):
    trace={};hooks=[]
    for name,module in model.named_modules():
        parts=name.split(".")
        if len(parts)<3 or parts[0]!="layers" or not parts[1].isdigit() or int(parts[1])>=CUT:
            continue
        if not ("routing" in name.lower() or "router" in name.lower() or "topkgating" in type(module).__name__.lower()):
            continue
        def hook(_m,args,output,n=name):
            entry=[{"shape":list(t.shape),"dtype":str(t.dtype),"sha256":tensor_hash(t)} for t in tensors(output)]
            if type(_m).__name__=="GraniteMoeTopKGating":
                if not isinstance(output,(tuple,list)) or len(output)!=5:
                    raise RuntimeError("unexpected sparse router interface")
                sizes=output[3]
                if not isinstance(sizes,list) or len(sizes)!=_m.num_experts or sum(sizes)!=output[4].shape[0]*_m.top_k:
                    raise RuntimeError("invalid native expert allocation")
                entry.append({"expert_sizes":sizes,"top_k":_m.top_k})
            trace.setdefault(n,[]).append(entry)
        hooks.append(module.register_forward_hook(hook))
    if not hooks:raise RuntimeError("no actual sparse routing hook found")
    try:
        with torch.inference_mode():
            out=model(**inputs,use_cache=False,output_hidden_states=reference)
            hidden=out.hidden_states[CUT] if reference else out.last_hidden_state
            hidden=hidden.detach().cpu().contiguous().clone()
    finally:
        for h in hooks:h.remove()
    if not trace or not all(any(k.startswith(f"layers.{i}.") and any(v for v in rows) for k,rows in trace.items()) for i in range(CUT)):
        raise RuntimeError("missing router execution for exported layers")
    return hidden,trace

def make_prefix(config):
    prefix=AutoModel.from_config(config,trust_remote_code=False,
                   dtype=torch.bfloat16,attn_implementation="eager").eval()
    prefix.norm=torch.nn.Identity()
    prefix.requires_grad_(False)
    if any(p.dtype!=torch.bfloat16 for p in prefix.parameters() if p.is_floating_point()):
        raise RuntimeError("fragment parameter precision mismatch")
    return prefix

def export(folder):
    folder.mkdir(parents=True,exist_ok=False)
    package=folder/"package";package.mkdir()
    report={"contract":"dev256-granite-moe-two-layer-export-v1","stage":"EXPORT",
            "model":MODEL,"revision":REV,"source_weight_sha256":WEIGHTS,"precision":"BF16",
            "cut":CUT,"promotion":False,"full_assimilation_pass":False}
    try:
        source=Path(snapshot_download(MODEL,revision=REV,allow_patterns=[
            "*.json","*.safetensors","*.txt","*.model","*.jinja","README.md","LICENSE*"]))
        if source.name!=REV or sha_file(source/"model.safetensors")!=WEIGHTS:
            raise RuntimeError("source revision or exact weights mismatch")
        tok=AutoTokenizer.from_pretrained(source,local_files_only=True,trust_remote_code=False)
        model=AutoModelForCausalLM.from_pretrained(source,local_files_only=True,
            trust_remote_code=False,use_safetensors=True,dtype=torch.bfloat16,attn_implementation="eager").eval()
        model.requires_grad_(False)
        if model_hash(model)!=SOURCE_STATE:raise RuntimeError("dev254 state pin mismatch")
        cfg=copy.deepcopy(model.config)
        cfg.num_hidden_layers=CUT
        if isinstance(getattr(cfg,"layer_types",None),list):cfg.layer_types=cfg.layer_types[:CUT]
        prefix=make_prefix(cfg)
        state=model.model.state_dict()
        wanted=list(prefix.state_dict())
        prefix.load_state_dict({k:state[k] for k in wanted},strict=True)
        if any(p.data_ptr()==dict(model.model.named_parameters())[k].data_ptr() for k,p in prefix.named_parameters()):
            raise RuntimeError("shared storage")
        # Transformers 4.57.1 stores packed experts as input/output_linear,
        # not as a parameter name containing "expert". Verify exact ABI.
        for i in range(CUT):
            stem=f"layers.{i}.block_sparse_moe."
            shapes={stem+"input_linear.weight":(cfg.num_local_experts,2*cfg.intermediate_size,cfg.hidden_size),
                    stem+"output_linear.weight":(cfg.num_local_experts,cfg.hidden_size,cfg.intermediate_size),
                    stem+"router.layer.weight":(cfg.num_local_experts,cfg.hidden_size)}
            for key,shape in shapes.items():
                if key not in wanted or tuple(state[key].shape)!=shape:
                    raise RuntimeError("missing sparse dependency: "+key)
        report["sparse_dependencies_verified"]=True
        references={};rows=[]
        for i,text in enumerate(TEXTS):
            inputs=tok(text,return_tensors="pt")
            expected,routing=capture(model.model,inputs,reference=True)
            actual,local=capture(prefix,inputs,reference=False)
            exact=bool(torch.equal(expected,actual))
            rows.append({"text":text,"exact":exact,"routing_exact":routing==local,
                         "routing":routing,"output_sha256":tensor_hash(expected),
                         "max_abs_error":float((expected.float()-actual.float()).abs().max())})
            references[f"hidden.{i}"]=expected
            for k,v in inputs.items():references[f"input.{i}.{k}"]=v.contiguous().clone()
        if not all(r["exact"] and r["routing_exact"] for r in rows):
            raise RuntimeError("source-interface replay mismatch")
        if model_hash(model)!=SOURCE_STATE:raise RuntimeError("source changed")
        pin=model_hash(prefix)
        cfg.save_pretrained(package)
        tok.save_pretrained(package)
        for name in ("README.md","LICENSE","LICENSE.txt"):
            if (source/name).is_file():(package/name).write_bytes((source/name).read_bytes())
        save_file({k:v.detach().cpu().contiguous().clone() for k,v in prefix.state_dict().items()},str(package/"fragment.safetensors"))
        save_file(references,str(folder/"reference.safetensors"))
        report.update(status="COMPLETED",prefix_state_sha256=pin,
                      parameters=sum(p.numel() for p in prefix.parameters()),
                      tensor_count=len(wanted),tensor_names=wanted,
                      experts_per_layer=getattr(cfg,"num_local_experts",None),
                      active_per_token=getattr(cfg,"num_experts_per_tok",None),
                      package_manifest={str(p.relative_to(package)):sha_file(p) for p in sorted(package.rglob("*")) if p.is_file()},
                      reference_sha256=sha_file(folder/"reference.safetensors"),cases=rows,original_unchanged=True)
    except Exception as exc:
        report.update(status="FAILED",error=type(exc).__name__+": "+str(exc));raise
    finally:
        write(folder/"export.json",report)

def cold(folder):
    report=json.loads((folder/"export.json").read_text(encoding="utf-8"))
    package=folder/"package"
    result={"contract":report["contract"],"stage":"COLD","source_checkpoint_loaded":False,
            "full_model_loaded":False,"promotion":False,"full_assimilation_pass":False}
    try:
        if report["status"]!="COMPLETED":raise RuntimeError("incomplete export")
        manifest={str(p.relative_to(package)):sha_file(p) for p in sorted(package.rglob("*")) if p.is_file()}
        if manifest!=report["package_manifest"] or sha_file(folder/"reference.safetensors")!=report["reference_sha256"]:
            raise RuntimeError("package/reference manifest mismatch")
        cfg=AutoConfig.from_pretrained(package,local_files_only=True,trust_remote_code=False)
        if cfg.num_hidden_layers!=CUT:raise RuntimeError("wrong prefix size")
        prefix=make_prefix(cfg)
        prefix.load_state_dict(load_file(str(package/"fragment.safetensors")),strict=True)
        if model_hash(prefix)!=report["prefix_state_sha256"]:raise RuntimeError("cold state hash mismatch")
        tok=AutoTokenizer.from_pretrained(package,local_files_only=True,trust_remote_code=False)
        refs=load_file(str(folder/"reference.safetensors"))
        rows=[]
        for i,text in enumerate(TEXTS):
            inputs=tok(text,return_tensors="pt")
            input_exact=all(torch.equal(v,refs[f"input.{i}.{k}"]) for k,v in inputs.items())
            actual,routing=capture(prefix,inputs,reference=False)
            rows.append({"text":text,"input_exact":input_exact,
                         "hidden_exact":bool(torch.equal(actual,refs[f"hidden.{i}"])),
                         "routing_exact":routing==report["cases"][i]["routing"],
                         "output_sha256":tensor_hash(actual)})
        result.update(status="COMPLETED",cases=rows,unchanged=model_hash(prefix)==report["prefix_state_sha256"],
                      structural_pass=all(r["input_exact"] and r["hidden_exact"] and r["routing_exact"] for r in rows)
                      and model_hash(prefix)==report["prefix_state_sha256"])
    except Exception as exc:
        result.update(status="FAILED",error=type(exc).__name__+": "+str(exc));raise
    finally:
        write(folder/"cold.json",result)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--phase",choices=("export","cold"),required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(256)
    (export if a.phase=="export" else cold)(a.output)
if __name__=="__main__":main()
