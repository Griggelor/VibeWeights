"""Receiver-aware refinement of a compact, source-bound latent bridge.

Training-only downstream supervision, same frozen suffix and token head.
The holdout is not executed until fitting is complete. CPU/GPU explicit;
no full model, no gradients into original fragment parameters.
"""
import json
import shutil
import tempfile
from pathlib import Path
import torch
from safetensors.torch import save_file
from .abi import ContractError
from .factory import digest
from .qwen3_fragments import FragmentStore,_hash,_write,_hf
from .latent_bridge import (CONTRACT,LOGIT_ERROR_LIMIT,fit_features,apply_bridge,
                            _binding,_cases,_relative,_gate)

REPRESENTATION='token-rms-v2'
POLICY='receiver-loss-v1'


def refine(initial,pairs,reference_logits,receiver,*,epochs=3):
    """Fixed-budget optimizer, no holdout inputs or post-hoc checkpoint choice."""
    if (type(epochs) is not int or not 1<=epochs<=4 or len(pairs)!=len(reference_logits)
        or not 4<=len(pairs)<=64 or len(pairs)*epochs>128):
        raise ContractError('receiver bridge training budget')
    # Source tensors may originate in inference mode. Clone into normal
    # tensors before enabling input gradients through the frozen receiver.
    if torch.is_inference_mode_enabled():raise ContractError('receiver training inference mode')
    device=pairs[0][0].device
    params={k:torch.nn.Parameter(v.detach().to(device).clone()) for k,v in initial.items()}
    opt=torch.optim.AdamW(list(params.values()),lr=1e-4,weight_decay=0.)
    loss_rows=[]
    def loss(x,y,expected):
        h=apply_bridge(x,params,representation=REPRESENTATION)
        actual=receiver(h)
        # Normalize by actual training reference energies, not by the huge
        # input residual stream. Receiver error is the primary objective.
        logit=(actual-expected).square().mean()/expected.square().mean().clamp_min(1e-8)
        delta=(h-y).square().mean()/(y-x).square().mean().clamp_min(1e-8)
        total=logit+.05*delta
        return total,logit,delta
    for epoch in range(epochs):
        for i,((x,y),expected) in enumerate(zip(pairs,reference_logits)):
            opt.zero_grad(set_to_none=True)
            total,logit,delta=loss(x,y,expected)
            if not torch.isfinite(total):raise ContractError('receiver nonfinite loss')
            total.backward()
            norm=torch.nn.utils.clip_grad_norm_(list(params.values()),1.,error_if_nonfinite=True)
            opt.step()
            if any(not torch.isfinite(v).all() for v in params.values()):
                raise ContractError('receiver nonfinite weights')
            loss_rows.append({'epoch':epoch,'case':i,'loss':float(total.detach()),
                'logit_relative_squared':float(logit.detach()),'residual_relative_squared':float(delta.detach()),
                'gradient_norm':float(norm)})
    return {k:v.detach().cpu().contiguous() for k,v in params.items()},{
        'contract':POLICY,'epochs':epochs,'steps':len(loss_rows),'learning_rate':1e-4,
        'residual_weight':.05,'gradient_clip':1.,'training_losses':loss_rows}


def fit_receiver_experiment(store,source_stop,target_start,training,holdout,*,output,rank=32,epochs=3):
    binding=_binding(store,source_stop,target_start)
    train=_cases(store,training);held=_cases(store,holdout)
    if set(train)&set(held):raise ContractError('latent bridge disjoint inputs')
    if type(epochs) is not int or not 1<=epochs<=4 or len(train)*epochs>128:
        raise ContractError('receiver bridge training budget')
    if torch.is_inference_mode_enabled():raise ContractError('receiver training inference mode')
    output=Path(output).resolve()
    if output.exists():raise ContractError('latent bridge output exists')
    embed=store._load(store.manifest['embedding'])['weight'].to(store.device,dtype=torch.float32)
    source=store.load_span(0,source_stop);gap=store.load_span(source_stop,target_start)
    suffix=store.load_span(target_start,store.config.num_hidden_layers)
    _,_,_,_,Norm=_hf()
    norm=Norm(store.config.hidden_size,eps=store.config.rms_norm_eps)
    norm.load_state_dict(store._load(store.manifest['norm']),strict=True)
    norm=norm.to(store.device,dtype=torch.float32).eval().requires_grad_(False)
    def pair(tokens):
        with torch.inference_mode():
            x=source.forward(torch.nn.functional.embedding(torch.tensor([tokens],device=store.device),embed))
            y=gap.forward(x)
        return x.clone(),y.clone()
    def reference(h):
        with torch.inference_mode():
            v=torch.nn.functional.linear(norm(suffix.forward(h)[:,-1,:]),embed)
        return v.clone()
    def receiver(h):
        return torch.nn.functional.linear(norm(suffix.forward_grad(h)[:,-1,:]),embed)
    tp=[pair(x) for x in train]
    initial,fit=fit_features(tp,representation=REPRESENTATION,rank=rank)
    targets=[reference(y) for _,y in tp]
    fitted,receiver_fit=refine(initial,tp,targets,receiver,epochs=epochs)
    if any(p.grad is not None or p.requires_grad for layer in suffix.layers for p in layer.parameters()):
        raise ContractError('receiver original weights were trainable')
    del tp,targets
    arms={'identity':[],'initial':[],'learned':[]}
    with torch.no_grad():
        for tokens in held:
            x,y=pair(tokens);expected=reference(y)
            for name,candidate in [('identity',x),('initial',apply_bridge(x,initial,representation=REPRESENTATION)),
                                    ('learned',apply_bridge(x,fitted,representation=REPRESENTATION))]:
                actual=reference(candidate)
                arms[name].append({'tokens':len(tokens),'boundary_relative_error':_relative(candidate,y),
                    'logit_relative_error':_relative(actual,expected),
                    'last_argmax_equal':bool(torch.equal(actual.argmax(-1),expected.argmax(-1))),
                    'expected_argmax':int(expected.argmax(-1).item()),'actual_argmax':int(actual.argmax(-1).item())})
    passed=_gate(arms['learned'],arms['identity'])
    report={'arms':arms,'passed':passed,'admitted':passed,
        'gate':{'all_last_argmax_equal':True,'max_logit_relative_error':LOGIT_ERROR_LIMIT,
                'all_boundary_errors_improve_identity':True},
        'training_sha256':_hash(train),'holdout_sha256':_hash(held),'training_cases':len(train),
        'holdout_cases':len(held),'fit':fit,'receiver_fit':receiver_fit,
        'original_receiver_parameters_frozen':True}
    output.parent.mkdir(parents=True,exist_ok=True)
    stage=Path(tempfile.mkdtemp(prefix='.receiver-bridge-',dir=output.parent))
    try:
        path=stage/'bridge.safetensors';save_file(fitted,str(path),metadata={'contract':CONTRACT})
        m={'contract':CONTRACT,'binding':binding,'rank':fit['rank'],
           'parameters':sum(v.numel() for v in fitted.values()),'artifact_sha256':digest(path),
           'artifact_bytes':path.stat().st_size,'report':report,'torch':str(torch.__version__),
           'representation':REPRESENTATION,'training_policy':POLICY}
        _write(stage/'manifest.json',{'manifest':m,'sha256':_hash(m)})
        stage.rename(output)
        return m
    finally:
        if stage.exists():shutil.rmtree(stage)
