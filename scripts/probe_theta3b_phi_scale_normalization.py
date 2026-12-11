"""dev373: native full-window weight-scale experiment, no optimizer or Phi inference."""
import argparse
import math
import os
from pathlib import Path
import probe_theta3b_phi_reconstruction as old

abi=old.abi
ref=old.ref
discovery=old.discovery
size=old.size
require=old.require
CONTRACT='dev373-theta3b-phi-scale-normalization-v1'
SEEDS=(37301,37302)

def factors(state):
    import torch
    abi.check_order(state);abi.canonical(state)
    result={}
    for k,t in state.items():
        # PyTorch Linear uniform-initialization RMS, or vector-width reference.
        target=1./math.sqrt(3*t.shape[-1])
        rms=float(t.double().square().mean().sqrt())
        require(math.isfinite(rms) and rms>0,'nonzero finite source tensor RMS')
        factor=target/rms
        require(math.isfinite(factor) and factor>0,'finite positive scale')
        result[k]=factor
    return result

def transform(state,scales,inverse=False):
    import torch
    abi.check_order(state);abi.canonical(state)
    require(set(scales)==set(abi.ORDER) and all(type(v) is float and math.isfinite(v) and v>0
            for v in scales.values()),'complete positive scale metadata')
    out={k:(t.double()/scales[k] if inverse else t.double()*scales[k]).float() for k,t in state.items()}
    return abi.canonical(out)

def function_diagnostic(source,derived):
    import torch
    models={'original':old.native_model(source),**{k:old.native_model(v) for k,v in derived.items()}}
    result=[]
    with torch.inference_mode():
        for seed in SEEDS:
            rng=torch.Generator().manual_seed(seed)
            for n in (1,8,32):
                x=torch.randn(2,n,3072,generator=rng)
                y=torch.randn(2,n,3072,generator=rng)
                vals={k:m(x,y) for k,m in models.items()}
                o=vals.pop('original');vals['zero']=torch.zeros_like(o)
                result.append(dict(seed=seed,length=n,source_sha256=ref.vector_digest(x),
                    target_sha256=ref.vector_digest(y),original_delta_sha256=ref.vector_digest(o),
                    arms={k:dict(delta_sha256=ref.vector_digest(v),**old.error(o,v)) for k,v in vals.items()}))
    return result

def evaluate(snapshot,prior,codec,lape,arm,out,cold):
    import torch
    from safetensors.torch import load_file,save_file
    from theta.pipeline_weight_space import EncodedModel
    require(os.environ.get('HF_HUB_OFFLINE')=='1' and os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline mode')
    torch.set_num_threads(2);torch.manual_seed(373);torch.use_deterministic_algorithms(True)
    states,report,vectors=old.dependency(prior,codec,lape)
    state=states[arm+'.safetensors'];expected=report['result'][arm+'.safetensors']
    source_hash=ref.state_digest(state)
    scales=factors(state);direct={k:1. for k in abi.ORDER}
    sidecar=dict(contract=CONTRACT,source_state_sha256=source_hash,order=list(abi.ORDER),
                 direct=direct,normalized=scales,normalization='tensor-rms-to-1/sqrt(3*last-dimension)')
    if cold:
        require(discovery.read(out/'scales.json')==sidecar,'exact saved scale metadata')
        sidecar=discovery.read(out/'scales.json')
    else:discovery.dump(out/'scales.json',sidecar)
    spec=size.specification('3B');snap=discovery.read(snapshot)
    require(snap['variant']=='3B' and snap['revision']==spec['revision'],'pinned 3B snapshot')
    pipe=size.load(Path(snap['path']),spec,'cpu','bf16')
    before=ref.state_digest(pipe.model.state_dict())
    signals=old.assignments(vectors)[0]['correct']
    result={};material={'scales.json':discovery.sha(out/'scales.json')};derived={}
    for name in ('direct','normalized'):
        s=sidecar[name];scaled=transform(state,s)
        require(name!='direct' or ref.state_digest(scaled)==source_hash,'identity transform baseline')
        if name=='normalized':
            require(all(math.isclose(float(t.double().square().mean().sqrt()),
                1./math.sqrt(3*t.shape[-1]),rel_tol=1e-6) for t in scaled.values()),'actual target RMS')
        m=old.native_model(scaled)
        h=old.checked_windows(pipe,scaled,signals,expected,name=='direct')
        template=abi.template(.375 if cold else 0.)
        require(old.checked_windows(pipe,template,signals,expected,False)==h,'template layout and signal equality')
        enc=pipe.encode(m,lape=signals,batch_size=1)
        require(len(enc.latents)==3 and all(z.shape==(2048,128) and bool(torch.isfinite(z).all())
            for z in enc.latents),'native full windows')
        latent={f'window_{i:03d}':z.detach().cpu().contiguous().clone() for i,z in enumerate(enc.latents)}
        ln=name+'-latents.safetensors';rn=name+'-reconstructed.safetensors'
        if cold:
            stored=load_file(str(out/ln))
            require(ref.state_digest(stored)==ref.state_digest(latent),'exact cold re-encoding')
            latent=stored
        dec=pipe.decode(EncodedModel(latents=[latent[f'window_{i:03d}'] for i in range(3)],
            state_dict=template),lape=signals,batch_size=1).state_dict
        abi.check_order(dec);dec=transform(abi.canonical(dec),s,inverse=True)
        old.native_model(dec)
        if cold:require(ref.state_digest(load_file(str(out/rn)))==ref.state_digest(dec),'exact cold restored weights')
        else:
            save_file(latent,str(out/ln));save_file({k:v.contiguous().clone() for k,v in dec.items()},str(out/rn))
        require(ref.state_digest(m.state_dict())==ref.state_digest(scaled),'frozen transformed source')
        material.update({n:discovery.sha(out/n) for n in (ln,rn)})
        derived[name]=dec
        result[name]=dict(transformed_source_sha256=ref.state_digest(scaled),window_signal_sha256=h,
            latent_state_sha256=ref.state_digest(latent),reconstructed_state_sha256=ref.state_digest(dec),
            weights=old.weight_metrics(state,dec))
        print(arm,name,result[name]['weights']['overall'],flush=True)
    require(result['direct']['window_signal_sha256']==result['normalized']['window_signal_sha256'],
            'identical actual LAPE signal binding')
    f=function_diagnostic(state,derived)
    require(ref.state_digest(state)==source_hash and ref.state_digest(pipe.model.state_dict())==before,
            'frozen original and Theta')
    informative=all(row['arms']['normalized']['relative_l2'] is not None for row in f)
    gates=dict(informative_nonzero_original=informative,
        normalized_better_than_direct=informative and all(row['arms']['normalized']['relative_l2']<
            row['arms']['direct']['relative_l2'] for row in f),
        normalized_better_than_zero=informative and all(row['arms']['normalized']['relative_l2']<1. for row in f),
        normalized_relative_l2_at_most_half=informative and all(row['arms']['normalized']['relative_l2']<=.5 for row in f),
        output_weight_error_improved=result['normalized']['weights']['tensors']['output.weight']['relative_l2']<
            result['direct']['weights']['tensors']['output.weight']['relative_l2'])
    return dict(contract=CONTRACT,status='COMPLETED',arm=arm,source_state_sha256=source_hash,
        source_file_sha256=discovery.PRIOR_PINS[arm+'.safetensors'],codec_pins=old.CODEC_PINS,lape_pins=old.LAPE_PINS,
        theta_revision=spec['revision'],theta_state_sha256=before,torch=torch.__version__,device='cpu',precision='bf16',
        result=result,scales=sidecar,material_sha256=material,function_diagnostic=f,diagnostic_gates=gates,
        source_and_theta_unchanged=True,source_values_supplied_to_decoder=False,source_scale_metadata_used=True,
        training_steps=0,synthetic_hidden_state_only=True,language_model_executed=False,source_rule_gate_pass=False,
        semantic_gain_pass=False,assimilation_pass=False,admission=False)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('run','cold'))
    for k in ('snapshot-file','prior','codec','lape','output'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--arm',required=True,choices=old.ARMS)
    a=p.parse_args()
    if a.phase=='run':a.output.mkdir(parents=True,exist_ok=False)
    r=evaluate(a.snapshot_file,a.prior,a.codec,a.lape,a.arm,a.output,a.phase=='cold')
    if a.phase=='run':discovery.dump(a.output/'report.json',r)
    else:
        exact=r==discovery.read(a.output/'report.json')
        discovery.dump(a.output/'cold.json',dict(cold_exact=exact,report_sha256=discovery.sha(a.output/'report.json'),
            training_steps=0,actual=r,zero_vs_sentinel_schema_only=True))
        require(exact,'exact cold scale-normalized reconstruction')

if __name__=='__main__':main()
