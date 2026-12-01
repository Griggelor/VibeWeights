"""Real original Olmicro reference, independent material prefix and cache parity."""
import argparse
import json
import os
from pathlib import Path
import torch
from vibeweights.abi import ContractError
from vibeweights.olmicro_reference import (verified_reference,verify_data,OlmicroPrefix,
    state_bytes,STATE_NAMES,DEPTH,REVISION,MAX_TOKENS)

def max_delta(a,b,*,atol=1e-6,rtol=1e-6):
    if a.shape!=b.shape or not torch.isfinite(a).all() or not torch.isfinite(b).all():
        raise ContractError("Olmicro tensor shape or finite parity")
    error=float((a-b).abs().max())
    if not torch.allclose(a,b,atol=atol,rtol=rtol):raise ContractError(f"Olmicro numeric parity {error}")
    return error

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data",type=Path,required=True);parser.add_argument("--code",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True);args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    receipt=json.loads((args.data/"source-receipt.json").read_text())
    root=args.data/"model";verify_data(root,receipt)
    if os.environ.get("HF_HUB_OFFLINE")!="1" or os.environ.get("TRANSFORMERS_OFFLINE")!="1":
        raise ContractError("Olmicro reference must be offline")
    ref=verified_reference(args.code)
    torch.manual_seed(99001);torch.set_num_threads(2)
    full,info=ref.OlmicroForCausalLM.from_pretrained(str(root),local_files_only=True,use_safetensors=True,
                  dtype=torch.float32,attn_implementation="eager",output_loading_info=True)
    full.eval().requires_grad_(False)
    if info.get("missing_keys") or info.get("mismatched_keys") or info.get("error_msgs") or any(
        not k.startswith("mtp.") for k in info.get("unexpected_keys",[])):
        raise ContractError(f"Olmicro checkpoint not exact: {info}")
    if not 200_000_000<=sum(p.numel() for p in full.parameters())<=350_000_000:
        raise ContractError("Olmicro original model parameter bounds")
    prefix=OlmicroPrefix(ref,full.config)
    original=full.model.state_dict()
    own={k:original[k].detach().cpu().contiguous().clone() for k in prefix.state_dict()}
    prefix.load_state_dict(own,strict=True)
    del own
    if any(p.data_ptr()==original[k].data_ptr() for k,p in prefix.named_parameters()):
        raise ContractError("Olmicro prefix aliases original")
    path=args.output/"prefix.safetensors";sha=prefix.save_material(path)
    restored=OlmicroPrefix(ref,full.config);restored.load_material(path,sha)
    for k,t in prefix.state_dict().items():
        if not torch.equal(t,restored.state_dict()[k]) or t.data_ptr()==restored.state_dict()[k].data_ptr():
            raise ContractError("Olmicro material reload")
    capture={}
    hooks=[layer.register_forward_hook(lambda m,a,o,i=i:capture.__setitem__(i,o.detach().clone()))
           for i,layer in enumerate(full.model.layers[:DEPTH])]
    results=[]
    try:
        @torch.inference_mode()
        def original_forward(tokens,cache=None):
            capture.clear()
            full.model(input_ids=tokens,use_cache=cache is not None,past_key_values=cache)
            if set(capture)!=set(range(DEPTH)):raise ContractError("Olmicro reference hook coverage")
            return [capture[i] for i in range(DEPTH)]
        rng=torch.Generator().manual_seed(99002)
        for n in (1,5,17,31):
            x=torch.randint(0,full.config.vocab_size,(1,n+4),generator=rng)
            y=original_forward(x);a=prefix(x);b=restored(x)
            dense=max(max_delta(v,w) for v,w in zip(y,a))
            reload=max(max_delta(v,w) for v,w in zip(a,b))
            source_cache=ref.OlmicroDynamicCache(config=full.config)
            local_cache=restored.fresh_cache();chunks=[];end=0
            for length in (n,1,3):
                start=end;end+=length
                z=x[:,start:end]
                expected=original_forward(z,source_cache);actual=restored(z,local_cache)
                layer=max(max_delta(v,w) for v,w in zip(expected,actual))
                cache_err=0.;state_counts={}
                for name in STATE_NAMES:
                    p=getattr(source_cache,name)[:DEPTH];q=getattr(local_cache,name)
                    state_counts[name]=0
                    for v,w in zip(p,q):
                        if (v is None)!=(w is None):raise ContractError("Olmicro missing state")
                        if v is not None:
                            cache_err=max(cache_err,max_delta(v,w));state_counts[name]+=1
                if state_counts!={"recurrent_states":4,"key_cache":1,"value_cache":1,
                                  "conv_states_q":4,"conv_states_k":4,"conv_states_v":4}:
                    raise ContractError("Olmicro cache coverage")
                if local_cache.get_seq_length()!=end:raise ContractError("Olmicro cache length")
                # Chunk-vs-whole is a separate numerical stability test,
                # not an exact same-execution comparison.
                continuity=max(max_delta(v,w[:,start:end],atol=2e-3,rtol=2e-3) for v,w in zip(actual,y))
                chunks.append({"tokens":length,"total":end,"layer_max_abs_delta":layer,
                    "state_max_abs_delta":cache_err,"cache_bytes":state_bytes(local_cache),
                    "continuity_max_abs_delta":continuity,"state_counts":state_counts})
            results.append({"prefill_tokens":n,"no_cache_max_abs_delta":dense,"material_reload_max_abs_delta":reload,"chunks":chunks})
        for x in (torch.zeros((1,MAX_TOKENS+1),dtype=torch.long),torch.tensor([[-1]]),torch.zeros((2,1),dtype=torch.long)):
            try:restored(x)
            except ContractError:pass
            else:raise ContractError("Olmicro failed input bounds")
    finally:
        for hook in hooks:hook.remove()
    report={"status":"COMPLETED","model":receipt["model"],"model_revision":receipt["revision"],
        "code_revision":REVISION,"source_receipt":receipt,"layers":list(prefix.config.layer_types),
        "model_parameters":sum(p.numel() for p in full.parameters()),"prefix_parameters":sum(p.numel() for p in prefix.parameters()),
        "prefix_sha256":sha,"prefix_bytes":path.stat().st_size,"cpu_dtype":"float32",
        "cases":results,"independent_material_reload":True,"fallback_only":True,
        "scope":"original layer/attention and recurrent state numerical parity; no semantic or population competence claim"}
    (args.output/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k!="source_receipt"},indent=2))
    return 0
if __name__=="__main__":raise SystemExit(main())
