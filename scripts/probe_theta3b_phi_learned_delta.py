"""dev378: frozen Theta reconstructs the learned change relative to exact common init."""
import argparse
import os
from pathlib import Path
import probe_theta3b_phi_reconstruction as old
import probe_theta3b_phi_scale_normalization as norm
import probe_phi_normalized_native_confirmation as native
from probe_native_bootstrap_comparison import model_hash
abi=old.abi
ref=old.ref
discovery=old.discovery
size=old.size
require=old.require
CONTRACT='dev378-theta3b-phi-learned-delta-v1'
INIT_HASH='1e30d3482cc2d44320857e74c481997fc2276fbca03e9522821b98f0572e7806'
SEEDS=(37801,37802)

def initial(prior):
    m=abi.adapter()
    r=discovery.read(prior/'report.json')
    require(model_hash(m)==INIT_HASH and all(x['training']['before']==INIT_HASH for x in r['material'].values()),
            'exact shared native training initializer')
    return abi.canonical(m.state_dict())

def difference(state,base):
    abi.check_order(state);abi.check_order(base)
    abi.canonical(state);abi.canonical(base)
    return abi.canonical({k:(state[k].double()-base[k].double()).float() for k in abi.ORDER})

def add_delta(base,delta):
    abi.check_order(base);abi.check_order(delta)
    abi.canonical(base);abi.canonical(delta)
    return abi.canonical({k:(base[k].double()+delta[k].double()).float() for k in abi.ORDER})

def roundtrip_receipt(state,base,delta):
    import torch
    roundtrip=add_delta(base,delta)
    # Float32 differences need not preserve exact source bits. Report this, don't claim exact codec.
    return dict(exact=all(torch.equal(state[k],roundtrip[k]) for k in abi.ORDER),
        unequal_values={k:int(state[k].ne(roundtrip[k]).sum()) for k in abi.ORDER},
        max_abs={k:float((state[k].double()-roundtrip[k].double()).abs().max()) for k in abi.ORDER},
        raw_delta_sha256=ref.state_digest(delta),roundtrip_state_sha256=ref.state_digest(roundtrip))

def full_control(folder,arm,source):
    from safetensors.torch import load_file
    pins=native.PINS[arm]
    require(set(p.name for p in folder.iterdir())==set(pins) and
        all(discovery.sha(folder/n)==h for n,h in pins.items()),'exact dev373 final material')
    r,c=old.pinned_report(folder,pins)
    require(r['contract']==norm.CONTRACT and r['status']=='COMPLETED' and r['arm']==arm
        and r['source_state_sha256']==ref.state_digest(source) and not r['admission']
        and r['diagnostic_gates']['normalized_better_than_direct']
        and not r['diagnostic_gates']['normalized_relative_l2_at_most_half'],
        'exact prior normalized full comparison, failed absolute functional gate preserved')
    state=abi.canonical(load_file(str(folder/'normalized-reconstructed.safetensors')))
    require(ref.state_digest(state)==r['result']['normalized']['reconstructed_state_sha256'],
            'exact saved normalized full state')
    return state,r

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
                require(torch.equal(vals['initializer'],vals['zero']),'exact initializer zero residual')
                result.append(dict(seed=seed,length=n,source_sha256=ref.vector_digest(x),
                    target_sha256=ref.vector_digest(y),original_delta_sha256=ref.vector_digest(o),
                    arms={k:dict(delta_sha256=ref.vector_digest(v),**old.error(o,v)) for k,v in vals.items()}))
    return result

def evaluate(snapshot,prior,codec,lape,full,arm,out,cold):
    import torch
    from safetensors.torch import load_file,save_file
    from theta.pipeline_weight_space import EncodedModel
    require(os.environ.get('HF_HUB_OFFLINE')=='1' and os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline mode')
    torch.set_num_threads(2);torch.manual_seed(378);torch.use_deterministic_algorithms(True)
    states,report,vectors=old.dependency(prior,codec,lape)
    state=states[arm+'.safetensors'];expected=report['result'][arm+'.safetensors']
    source_hash=ref.state_digest(state)
    base=initial(prior);base_hash=ref.state_digest(base)
    delta=difference(state,base);roundtrip=roundtrip_receipt(state,base,delta)
    scales=norm.factors(delta);scaled=norm.transform(delta,scales)
    full_state,full_report=full_control(full,arm,state)
    sidecar=dict(contract=CONTRACT,source_state_sha256=source_hash,initial_model_sha256=INIT_HASH,
        initial_state_sha256=base_hash,order=list(abi.ORDER),scales=scales,
        normalization='delta-tensor-rms-to-1/sqrt(3*last-dimension)')
    if cold:
        require(discovery.read(out/'scales.json')==sidecar,'exact saved scale metadata')
        sidecar=discovery.read(out/'scales.json')
    else:discovery.dump(out/'scales.json',sidecar)
    spec=size.specification('3B');snap=discovery.read(snapshot)
    require(snap['variant']=='3B' and snap['revision']==spec['revision'],'pinned 3B snapshot')
    pipe=size.load(Path(snap['path']),spec,'cpu','bf16')
    before=ref.state_digest(pipe.model.state_dict())
    require(before==full_report['theta_state_sha256'],'same frozen Theta as saved full control')
    signals=old.assignments(vectors)[0]['correct']
    h=old.checked_windows(pipe,scaled,signals,expected,False)
    require(h==full_report['result']['normalized']['window_signal_sha256'],'same ordered LAPE signals')
    m=old.native_model(scaled)
    enc=pipe.encode(m,lape=signals,batch_size=1)
    require(len(enc.latents)==3 and all(z.shape==(2048,128) and bool(torch.isfinite(z).all())
        for z in enc.latents),'exact full-window latent ABI')
    latent={f'window_{i:03d}':z.detach().cpu().contiguous().clone() for i,z in enumerate(enc.latents)}
    ln='delta-latents.safetensors';rn='delta-reconstructed.safetensors';dn='decoded-delta.safetensors'
    if cold:
        saved=load_file(str(out/ln))
        require(ref.state_digest(saved)==ref.state_digest(latent),'exact cold re-encoding')
        latent=saved
    # Public decoder receives only the schema, not the original learned weights or deltas.
    template=abi.template(.375 if cold else 0.)
    require(old.checked_windows(pipe,template,signals,expected,False)==h,'schema-only signal binding')
    raw=pipe.decode(EncodedModel(latents=[latent[f'window_{i:03d}'] for i in range(3)],state_dict=template),
        lape=signals,batch_size=1).state_dict
    abi.check_order(raw);decoded=norm.transform(abi.canonical(raw),sidecar['scales'],inverse=True)
    restored=add_delta(base,decoded);old.native_model(restored)
    if cold:
        require(ref.state_digest(load_file(str(out/rn)))==ref.state_digest(restored)
            and ref.state_digest(load_file(str(out/dn)))==ref.state_digest(decoded),'exact cold trained-state reconstruction')
    else:
        for n,s in ((ln,latent),(rn,restored),(dn,decoded)):
            save_file({k:v.contiguous().clone() for k,v in s.items()},str(out/n))
    material={n:discovery.sha(out/n) for n in ('scales.json',ln,rn,dn)}
    f=function_diagnostic(state,{'initializer':base,'normalized_full':full_state,'normalized_delta':restored})
    require(ref.state_digest(state)==source_hash and ref.state_digest(base)==base_hash
        and ref.state_digest(m.state_dict())==ref.state_digest(scaled)
        and ref.state_digest(pipe.model.state_dict())==before,'frozen source/init/Theta')
    informative=all(row['arms']['normalized_delta']['relative_l2'] is not None for row in f)
    gates=dict(informative_nonzero_original=informative,
        delta_better_than_full=informative and all(row['arms']['normalized_delta']['relative_l2']<
            row['arms']['normalized_full']['relative_l2'] for row in f),
        delta_better_than_zero=informative and all(row['arms']['normalized_delta']['relative_l2']<1. for row in f),
        delta_relative_l2_at_most_half=informative and all(row['arms']['normalized_delta']['relative_l2']<=.5 for row in f))
    return dict(contract=CONTRACT,status='COMPLETED',arm=arm,source_state_sha256=source_hash,
        source_file_sha256=discovery.PRIOR_PINS[arm+'.safetensors'],codec_pins=old.CODEC_PINS,lape_pins=old.LAPE_PINS,
        full_pins=native.PINS[arm],theta_revision=spec['revision'],theta_state_sha256=before,
        torch=torch.__version__,device='cpu',precision='bf16',scales=sidecar,raw_delta_roundtrip=roundtrip,
        learned_delta_norms={k:float(delta[k].double().norm()) for k in abi.ORDER},
        initial_state_sha256=base_hash,latent_state_sha256=ref.state_digest(latent),
        decoded_delta_state_sha256=ref.state_digest(decoded),restored_state_sha256=ref.state_digest(restored),
        material_sha256=material,window_signal_sha256=h,weights={
            'normalized_full':old.weight_metrics(state,full_state),
            'normalized_delta':old.weight_metrics(state,restored),
            'decoded_delta':old.weight_metrics(delta,decoded)},
        function_diagnostic=f,diagnostic_gates=gates,source_and_theta_unchanged=True,
        decoder_received_original_learned_values=False,shared_exact_initializer_required=True,
        same_job_full_encode_control=False,training_steps=0,synthetic_hidden_state_only=True,
        language_model_executed=False,source_rule_gate_pass=False,semantic_gain_pass=False,assimilation_pass=False,admission=False)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('run','cold'))
    for k in ('snapshot-file','prior','codec','lape','full','output'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--arm',required=True,choices=old.ARMS)
    a=p.parse_args()
    if a.phase=='run':a.output.mkdir(parents=True,exist_ok=False)
    r=evaluate(a.snapshot_file,a.prior,a.codec,a.lape,a.full,a.arm,a.output,a.phase=='cold')
    if a.phase=='run':discovery.dump(a.output/'report.json',r)
    else:
        exact=r==discovery.read(a.output/'report.json')
        discovery.dump(a.output/'cold.json',dict(cold_exact=exact,report_sha256=discovery.sha(a.output/'report.json'),
            training_steps=0,actual=r,zero_vs_sentinel_schema_only=True))
        require(exact,'exact cold learned delta reconstruction')
if __name__=='__main__':main()
