"""dev370: frozen Theta-3B reconstruction of real Phi adapters.
Separate correctly keyed and cyclically permuted LAPE, native full windows,
source-value-free decode and synthetic adapter-function diagnostics only.
"""
import argparse
import os
from pathlib import Path
import probe_phi_theta_multiwindow_abi as abi
import probe_theta_source_compatibility as discovery
import probe_theta_reference_roundtrip as ref
import probe_theta_size_reconstruction as size

CONTRACT='dev370-theta3b-phi-native-reconstruction-v1'
CODEC_PINS={'report.json':'d4596e5a9f671ac19ad7156d015f758b27e7c615fd286ba27a922fae163c4956',
            'cold.json':'4572c148c238535e2cecda59e55c6c66f713d33c873a2902371ece3884ca41a5'}
LAPE_PINS={'report.json':'2fee85ba72ce5f68dc732acc1d745d3f9d2b71bf7d107abfe929a9c8698b81b2',
           'cold.json':'c3d858de5e7577030518643127de8ed3537cfdf3914a8b1f0acacbd28a8e9460',
           'custom-lape.safetensors':'fc18de74fa6102899a4929ea1a1e7d0007d69a7ab69f4ed16087c404a0075b18',
           'custom-raw.safetensors':'443626c34e6ce60fbeb3589ddc7bfb3a872a10f41724958801fc428a23e5b562',
           'reference-screen.json':'a80f5fd7634406c2ae36e102bb8bc9e49de2015eff67cefee3ef041f975d1418',
           'reference-vectors.safetensors':'1170d15456b9c91ee418586a8ac75ecf753788e8743e8f34468c57109ae2061d',
           'warmup-vectors.safetensors':'11e4498630b53326e1f0b8eaa98ef58fd0988efff66fab4a5eeb01a7bbd5fa7c',
           'warmup.json':'5d97871487ea804bbb3ac3204f151dbf00a6fdd853a0215a8c17713f02e90d0c'}
ARMS=('a','b','a-control','b-control')
SEEDS=(37001,37002)
require=discovery.require


def pinned_report(path,pins):
    require(all(discovery.sha(path/n)==h for n,h in pins.items()),'exact dependency member pins')
    r=discovery.read(path/'report.json');c=discovery.read(path/'cold.json')
    require(c['cold_exact'] and c['training_steps']==0 and c['actual']==r
            and c['report_sha256']==pins['report.json'],'exact dependency cold')
    return r,c


def dependency(prior,codec,lape):
    import torch
    from safetensors.torch import load_file
    r,c=pinned_report(codec,CODEC_PINS)
    d,dc=pinned_report(lape,LAPE_PINS)
    require(r['contract']==abi.CONTRACT and r['status']=='COMPLETED'
        and tuple(r['native_order'])==abi.ORDER and tuple(r['window_rows'])==abi.ROWS
        and r['valid_weights']==abi.TOTAL and not r['theta_model_executed']
        and not r['admission'] and r['original_file_sha256']==discovery.PRIOR_PINS,
        'exact qualified raw codec dependency')
    require(d['contract']=='dev369-phi-preconditioned-custom-lape-v1' and d['status']=='COMPLETED'
        and tuple(d['native_order'])==abi.ORDER and d['adapter_material_sha256']==discovery.PRIOR_PINS
        and d['generated_candidates']==7 and d['custom_lape_generated'] and dc['warmup_exact']
        and d['source_unchanged'] and not d['admission'] and not d['custom_lape_behavior_qualified'],
        'exact technical LAPE dependency, not semantic qualification')
    for n,h in LAPE_PINS.items():
        if n not in ('report.json','cold.json'):
            require(discovery.sha(lape/('cold-'+n))==h,'exact cold LAPE material '+n)
    screen=discovery.read(lape/'reference-screen.json')
    require(screen['screen']['passed'] and screen['historical_prefix_gate'] and screen['historical_raw_exact'],
            'qualified measured reference screen')
    vectors=load_file(str(lape/'custom-lape.safetensors'))
    raw=load_file(str(lape/'custom-raw.safetensors'))
    require(set(vectors)==set(raw)==set(abi.ORDER) and ref.state_digest(vectors)==d['lape_state_sha256']
            and ref.state_digest(raw)==d['raw_state_sha256'],'exact vector state')
    for row in d['records']:
        k=row['tensor_key'];v=vectors[k];x=raw[k]
        require(tuple(row['shape'])==abi.custom.SCHEMA[k] and v.shape==(512,) and x.shape==(4096,)
            and v.dtype==x.dtype==torch.float32 and bool(torch.isfinite(x).all()) and bool(torch.isfinite(v).all())
            and ref.vector_digest(v)==row['lape_sha256'] and ref.vector_digest(x)==row['raw_sha256']
            and torch.allclose(v,x[:512]/x[:512].norm(),atol=1e-7,rtol=1e-6),'verified custom vector '+k)
    require(len({ref.vector_digest(v) for v in vectors.values()})==7,'distinct vectors')
    source=abi.read_prior(prior)
    require(all(ref.state_digest(s)==r['result'][k]['state_sha256'] for k,s in source.items()),
            'actual original native state identity')
    return source,r,vectors


def assignments(vectors):
    require(set(vectors)==set(abi.ORDER),'all seven LAPE vectors')
    order=abi.ORDER
    correct={k:vectors[k] for k in order}
    mapping={k:order[(i+1)%len(order)] for i,k in enumerate(order)}
    permuted={k:vectors[mapping[k]] for k in order}
    require(all(ref.vector_digest(correct[k])!=ref.vector_digest(permuted[k]) for k in order),
            'fixed derangement, no unchanged assignment')
    return {'correct':correct,'permuted':permuted},{'correct':dict(zip(order,order)),'permuted':mapping}


def checked_windows(pipe,state,signals,expected,check_tokens):
    import torch
    from theta.prompt import prepare_lape
    w=pipe.prepare_state(state,signals)
    require(abi.window_receipt(w)==expected['structure'],'exact dev367 window ABI')
    if check_tokens:
        require([ref.vector_digest(x.tokens) for x in w]==expected['window_token_hashes'],
                'exact dev367 source token hashes')
    v=torch.stack([prepare_lape(signals[k],512) for k in abi.ORDER])
    for x in w:
        require(set(x.signals)=={'description','lape'} and not bool(x.signals['description'].any())
                and torch.equal(x.signals['lape'],v[x.pos[:,0].long()]),'actual ordered LAPE signal binding')
    return [ref.vector_digest(x.signals['lape']) for x in w]


def native_model(state):
    m=abi.adapter()
    m.load_state_dict(abi.canonical(state),strict=True)
    return m


def error(a,b):
    import torch
    a,b=a.double(),b.double()
    d=(a-b).norm();n=a.norm();bn=b.norm()
    require(bool(torch.isfinite(d)) and bool(torch.isfinite(n)) and bool(torch.isfinite(bn)),
            'finite error metric')
    return dict(relative_l2=float(d/n) if float(n)>0 else None,mse=float((a-b).square().mean()),
                max_abs=float((a-b).abs().max()),reference_norm=float(n),candidate_norm=float(bn),
                cosine=float((a*b).sum()/(n*bn)) if float(n)>0 and float(bn)>0 else None)


def function_diagnostic(source,derived):
    import torch
    models={'original':native_model(source),**{k:native_model(v) for k,v in derived.items()}}
    result=[]
    with torch.inference_mode():
        for seed in SEEDS:
            rng=torch.Generator().manual_seed(seed)
            for n in (1,8,32):
                x=torch.randn(2,n,3072,generator=rng)
                y=torch.randn(2,n,3072,generator=rng)
                vals={k:m(x,y) for k,m in models.items()}
                o=vals['original']
                vals['zero']=torch.zeros_like(o)
                result.append(dict(seed=seed,length=n,source_sha256=ref.vector_digest(x),
                    target_sha256=ref.vector_digest(y),original_delta_sha256=ref.vector_digest(o),
                    arms={k:dict(delta_sha256=ref.vector_digest(v),**error(o,v)) for k,v in vals.items() if k!='original'}))
    return result


def weight_metrics(source,state):
    import torch
    return dict(overall=error(torch.cat([source[k].reshape(-1) for k in abi.ORDER]),
                              torch.cat([state[k].reshape(-1) for k in abi.ORDER])),
                tensors={k:error(source[k],state[k]) for k in abi.ORDER})


def execute(snapshot,prior,codec,lape,arm,out,cold):
    import torch
    from safetensors.torch import load_file,save_file
    from theta.pipeline_weight_space import EncodedModel
    require(os.environ.get('HF_HUB_OFFLINE')=='1' and os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline mode')
    torch.set_num_threads(2);torch.manual_seed(370);torch.use_deterministic_algorithms(True)
    states,report,vectors=dependency(prior,codec,lape)
    state=states[arm+'.safetensors'];expected=report['result'][arm+'.safetensors']
    source_hash=ref.state_digest(state)
    spec=size.specification('3B');snap=discovery.read(snapshot)
    require(snap['variant']=='3B' and snap['revision']==spec['revision'],'pinned 3B snapshot')
    pipe=size.load(Path(snap['path']),spec,'cpu','bf16')
    before=ref.state_digest(pipe.model.state_dict())
    model=native_model(state);maps,mapping=assignments(vectors)
    result={};material={};derived={}
    for name,signals in maps.items():
        h=checked_windows(pipe,state,signals,expected,True)
        template=abi.template(.375 if cold else 0.)
        require(checked_windows(pipe,template,signals,expected,False)==h,'template layout and signal equality')
        enc=pipe.encode(model,lape=signals,batch_size=1)
        require(len(enc.latents)==3 and all(z.shape==(2048,128) and bool(torch.isfinite(z).all()) for z in enc.latents),
                'actual three native latent windows')
        latent={f'window_{i:03d}':z.detach().cpu().contiguous().clone() for i,z in enumerate(enc.latents)}
        ln=name+'-latents.safetensors';rn=name+'-reconstructed.safetensors'
        if cold:
            stored=load_file(str(out/ln))
            require(ref.state_digest(stored)==ref.state_digest(latent),'exact same-backend re-encoding')
            latent=stored
        # The public decoder receives a schema-only state dict, never original values.
        dec=pipe.decode(EncodedModel(latents=[latent[f'window_{i:03d}'] for i in range(3)],state_dict=template),
                        lape=signals,batch_size=1).state_dict
        abi.check_order(dec);dec=abi.canonical(dec)
        native_model(dec)
        if cold:
            require(ref.state_digest(load_file(str(out/rn)))==ref.state_digest(dec),'exact cold schema-only reconstruction')
        else:
            save_file(latent,str(out/ln));save_file({k:v.contiguous().clone() for k,v in dec.items()},str(out/rn))
        material.update({n:discovery.sha(out/n) for n in (ln,rn)})
        derived[name]=dec
        result[name]=dict(lape_assignment=mapping[name],lape_state_sha256=ref.state_digest(signals),
            window_signal_sha256=h,latent_state_sha256=ref.state_digest(latent),
            reconstructed_state_sha256=ref.state_digest(dec),weights=weight_metrics(state,dec))
        print(arm,name,result[name]['weights']['overall'],flush=True)
    f=function_diagnostic(state,derived)
    require(ref.state_digest(state)==source_hash==ref.state_digest(model.state_dict())
        and ref.state_digest(pipe.model.state_dict())==before,'frozen originals and Theta')
    # Diagnostic thresholds are separate from technical reproducibility and language competence.
    informative=all(row['arms']['correct']['relative_l2'] is not None for row in f)
    gates=dict(informative_nonzero_original=informative,
        correct_better_than_zero=informative and all(row['arms']['correct']['relative_l2']<1. for row in f),
        correct_better_than_permuted=informative and all(row['arms']['correct']['relative_l2']<row['arms']['permuted']['relative_l2'] for row in f),
        correct_relative_l2_at_most_half=informative and all(row['arms']['correct']['relative_l2']<=.5 for row in f))
    return dict(contract=CONTRACT,status='COMPLETED',arm=arm,source_state_sha256=source_hash,codec_pins=CODEC_PINS,
        lape_pins=LAPE_PINS,source_file_sha256=discovery.PRIOR_PINS[arm+'.safetensors'],theta_revision=spec['revision'],
        theta_state_sha256=before,torch=torch.__version__,device='cpu',precision='bf16',window_rows=list(abi.ROWS),
        result=result,material_sha256=material,function_diagnostic=f,diagnostic_gates=gates,
        source_and_theta_unchanged=True,source_values_supplied_to_decoder=False,training_steps=0,
        synthetic_hidden_state_only=True,language_model_executed=False,source_rule_gate_pass=False,
        semantic_gain_pass=False,assimilation_pass=False,admission=False)


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('run','cold'))
    for k in ('snapshot-file','prior','codec','lape','output'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--arm',required=True,choices=ARMS)
    a=p.parse_args()
    if a.phase=='run':a.output.mkdir(parents=True,exist_ok=False)
    r=execute(a.snapshot_file,a.prior,a.codec,a.lape,a.arm,a.output,a.phase=='cold')
    if a.phase=='run':discovery.dump(a.output/'report.json',r)
    else:
        exact=r==discovery.read(a.output/'report.json')
        discovery.dump(a.output/'cold.json',dict(cold_exact=exact,report_sha256=discovery.sha(a.output/'report.json'),
            training_steps=0,actual=r,zero_vs_sentinel_schema_only=True))
        require(exact,'exact cold reconstruction and function diagnostic')


if __name__=='__main__':main()
