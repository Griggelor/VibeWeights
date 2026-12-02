"""Generate original numeric fixtures and verify standalone runtime.

Reference and legacy dependency environments share only data, not Python
objects, and both reconstruct material weights from the same pinned source.
"""
import argparse
import json
import os
from pathlib import Path
import torch
from safetensors.torch import save_file,load_file
from vibeweights.abi import ContractError
from vibeweights.olmicro_reference import verified_reference,verify_data,OlmicroPrefix,STATE_NAMES,DEPTH,_digest
from vibeweights.olmicro_native import NativeOlmicroPrefix

ATOL=2e-5
RTOL=2e-5
CASES=(5,31)

def make_reference(args,receipt,root):
    ref=verified_reference(args.code)
    if os.environ.get("HF_HUB_OFFLINE")!="1" or os.environ.get("TRANSFORMERS_OFFLINE")!="1":
        raise ContractError("reference offline required")
    full,info=ref.OlmicroForCausalLM.from_pretrained(str(root),local_files_only=True,use_safetensors=True,
                dtype=torch.float32,attn_implementation="eager",output_loading_info=True)
    full.eval().requires_grad_(False)
    if info.get("missing_keys") or info.get("mismatched_keys") or info.get("error_msgs") or any(
        not k.startswith("mtp.") for k in info.get("unexpected_keys",[])):
        raise ContractError("reference load not exact")
    # Reference is the already verified isolated original layer implementation.
    p=OlmicroPrefix(ref,full.config);p.load_state_dict({k:full.model.state_dict()[k] for k in p.state_dict()},strict=True)
    del full
    p.eval().requires_grad_(False)
    ts={};rng=torch.Generator().manual_seed(100001)
    for n in CASES:
        x=torch.randint(0,p.config.vocab_size,(1,n+4),generator=rng)
        ts[f"{n}/tokens"]=x
        for i,h in enumerate(p(x)):ts[f"{n}/whole/{i}"]=h.detach().contiguous().clone()
        state=p.fresh_cache();pos=0
        for j,length in enumerate((n,1,3)):
            for i,h in enumerate(p(x[:,pos:pos+length],state)):ts[f"{n}/{j}/h/{i}"]=h.detach().contiguous().clone()
            for name in STATE_NAMES:
                for i,t in enumerate(getattr(state,name)):
                    if t is not None:ts[f"{n}/{j}/{name}/{i}"]=t.detach().contiguous().clone()
            pos+=length
    target=args.output/"reference.safetensors";save_file(ts,str(target))
    info={"model_revision":receipt["revision"],"files":receipt["files"],"reference_sha256":_digest(target),
          "cases":list(CASES),"atol":ATOL,"rtol":RTOL,"source":"original pinned isolated Olmicro prefix"}
    (args.output/"reference.json").write_text(json.dumps(info,indent=2)+"\n")

def verify_native(args,receipt,root):
    refmeta=json.loads((args.reference/"reference.json").read_text())
    path=args.reference/"reference.safetensors"
    if (path.stat().st_size>64*1024**2 or _digest(path)!=refmeta["reference_sha256"]
        or refmeta["model_revision"]!=receipt["revision"] or refmeta["files"]!=receipt["files"]
        or refmeta["cases"]!=list(CASES) or refmeta["atol"]!=ATOL or refmeta["rtol"]!=RTOL):
        raise ContractError("native reference fixture identity")
    ts=load_file(str(path));used=set();errors=[]
    material=args.output/"prefix.safetensors"
    p=NativeOlmicroPrefix.from_source(root,receipt,material,device=args.device)
    def compare(key,t):
        expected=ts[key];used.add(key)
        if t.device!=p.device:raise ContractError("native numerical parity device")
        t=t.cpu()
        if tuple(expected.shape)!=tuple(t.shape) or expected.dtype!=t.dtype or not torch.allclose(t,expected,atol=ATOL,rtol=RTOL):
            raise ContractError("native numerical parity "+key+" "+str(float((t-expected).abs().max())))
        errors.append({"key":key,"max_abs_delta":float((t-expected).abs().max())})
    rejected=0;transitions=[]
    for n in CASES:
        key=f"{n}/tokens";x=ts[key].to(p.device);used.add(key)
        for i,h in enumerate(p.forward(x,state_transition_budget_bytes=p.state_payload_bytes(x.shape[1]))):compare(f"{n}/whole/{i}",h)
        state=p.fresh_state();pos=0
        for j,length in enumerate((n,1,3)):
            cap=p.state_bytes(state)+p.state_payload_bytes(pos+length)
            prior={name:list(getattr(state,name)) for name in STATE_NAMES}
            try:p.forward(x[:,pos:pos+length],state,state_transition_budget_bytes=cap-1)
            except ContractError as exc:
                if "Olmicro state transition budget exceeded" not in str(exc):raise
            else:raise ContractError("Olmicro insufficient state budget accepted")
            if state.tokens!=pos or any(a is not b for name in STATE_NAMES for a,b in zip(prior[name],getattr(state,name))):
                raise ContractError("Olmicro refusal changed state")
            rejected+=1;transitions.append(cap)
            for i,h in enumerate(p.forward(x[:,pos:pos+length],state,state_transition_budget_bytes=cap)):compare(f"{n}/{j}/h/{i}",h)
            for name in STATE_NAMES:
                for i,t in enumerate(getattr(state,name)):
                    if t is not None:compare(f"{n}/{j}/{name}/{i}",t)
            pos+=length
            if state.tokens!=pos:raise ContractError("native cache length")
    if used!=set(ts):raise ContractError("native fixture coverage")
    import importlib.metadata
    report={"status":"COMPLETED","model_revision":receipt["revision"],"torch_version":str(torch.__version__),
        "transformers_installed_version":importlib.metadata.version("transformers"),
        "material_sha256":p.sha256,"parameter_bytes":p.parameter_bytes,
        "device":str(p.device),"hip":torch.version.hip,"cuda":torch.version.cuda,
        "reference_sha256":refmeta["reference_sha256"],"comparisons":len(errors),
        "max_abs_delta":max(e["max_abs_delta"] for e in errors),"state_bytes_at_35":p.state_bytes(state),
        "state_budget_refusals":rejected,"transition_payload_bytes":transitions,
        "atol":ATOL,"rtol":RTOL,"errors":errors,"scope":"standalone PyTorch native numerical parity; no social competence claim"}
    (args.output/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k!="errors"},indent=2))

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--data",type=Path,required=True)
    parser.add_argument("--mode",choices=("reference","native"),required=True);parser.add_argument("--code",type=Path)
    parser.add_argument("--reference",type=Path);parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--device",default="cpu");args=parser.parse_args()
    if args.mode=="reference" and args.device!="cpu":parser.error("upstream reference remains CPU")
    args.output.mkdir(parents=True,exist_ok=False);root=args.data/"model"
    receipt=json.loads((args.data/"source-receipt.json").read_text());verify_data(root,receipt)
    torch.set_num_threads(2)
    if args.mode=="reference":make_reference(args,receipt,root)
    else:verify_native(args,receipt,root)
    return 0
if __name__=="__main__":raise SystemExit(main())
