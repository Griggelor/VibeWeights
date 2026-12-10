"""dev356 — matched native BF16 Theta-3B/200M reconstruction of exact trained reference."""
import argparse
import os
import time
from pathlib import Path
import probe_theta_source_compatibility as discovery
import probe_theta_reference_roundtrip as ref
import probe_theta_trained_reference_retention as trained
import probe_theta_latent_competence_refinement as prior
import probe_theta3b_source_qualification as source

CONTRACT='dev356-theta-size-native-reconstruction-v1'
PINS_PATH=Path(__file__).resolve().parents[1]/'evidence/v08-aba-theta3b-pins.json'
require=discovery.require


def specification(variant):
    require(variant in ('200M','3B'),'explicit Theta variant')
    if variant=='200M':
        return dict(repo=discovery.REPO,revision=discovery.PINNED_REVISION,
            config={'d_model':1024,'num_layers':8},files=ref.PINS)
    p=discovery.read(PINS_PATH)
    require(p['contract']=='dev356-theta3b-immutable-pins-v1' and p['repo']==source.REPO
        and p['code_revision']==discovery.CODE and p['config']=={'d_model':3072,'num_layers':14}
        and set(p['files'])==set(ref.PINS),'3B manifest ABI')
    require(all(p['files'][n]==ref.PINS[n] for n in ref.PINS if n.startswith('preprocessing/')),
        'identical bundled LAPE pins')
    return {k:p[k] for k in ('repo','revision','config','files')}


def checkpoint(path,spec):
    require(path.is_dir() and path.name==spec['revision'],'immutable snapshot directory')
    for n,p in spec['files'].items():discovery.verify_file(path/n,p)
    require(discovery.read(path/'model/config.json')==spec['config'],'exact architecture config')
    lape=discovery.read(path/'preprocessing/lape_config.json')
    # Both bundles have identical independently pinned legacy metadata bytes.
    discovery.bundled_lape_contract(lape,discovery.PINNED_REVISION,
        discovery.sha(path/'preprocessing/lape_config.json'),discovery.sha(path/'preprocessing/lape_index.json'))
    return lape


def prepare(variant,out):
    from huggingface_hub import snapshot_download
    spec=specification(variant)
    path=Path(snapshot_download(spec['repo'],revision=spec['revision'],allow_patterns=list(spec['files'])))
    checkpoint(path,spec)
    discovery.dump(out,dict(variant=variant,path=str(path),revision=spec['revision']))


def load(path,spec,device,precision):
    import torch
    from theta import ThetaModel,WeightSpacePipeline
    from theta.pipeline_weight_space import PIPELINE_CONFIG
    require(device in ('cpu','cuda') and (device!='cuda' or torch.cuda.is_available()),'explicit available device')
    require(precision in ('bf16','fp32'),'explicit precision')
    dtype={'bf16':torch.bfloat16,'fp32':torch.float32}[precision]
    lape=checkpoint(path,spec)
    # Load directly in selected dtype to avoid retaining an FP32 model clone.
    model,receipt=ThetaModel.from_pretrained(path,local_files_only=True,use_safetensors=True,
        dtype=dtype,output_loading_info=True)
    require(all(not receipt.get(k) for k in ('missing_keys','unexpected_keys','mismatched_keys','error_msgs')),
        'strict checkpoint state load')
    model=model.to(device).eval().requires_grad_(False)
    require(all(not p.requires_grad and p.dtype==dtype and p.device.type==device for p in model.parameters()),
        'frozen explicit source device and dtype')
    return WeightSpacePipeline(model=model,lape_config=lape,lape_store=None,**PIPELINE_CONFIG,use_amp=False)


def evaluate(path,spec,variant,device,precision,prior_dir,out,cold):
    import torch
    from safetensors.torch import load_file,save_file
    from theta.pipeline_weight_space import EncodedModel
    require(os.environ.get('HF_HUB_OFFLINE')=='1' and os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline mode')
    torch.set_num_threads(2);torch.manual_seed(356);torch.use_deterministic_algorithms(True)
    r,original,_,_,stored_lape=prior.dependency(prior_dir)
    t0=time.perf_counter()
    pipe=load(path,spec,device,precision)
    load_seconds=time.perf_counter()-t0
    before=ref.state_digest(pipe.model.state_dict())
    signals,receipt=trained.authentic_vectors(path)
    require(set(signals)==set(stored_lape) and all(torch.equal(v,stored_lape[k]) for k,v in signals.items()),'same authentic LAPE rows')
    source_state=original.state_dict();source_hash=ref.state_digest(source_state)
    t0=time.perf_counter()
    enc=pipe.encode(original,lape=signals,batch_size=1)
    encode_seconds=time.perf_counter()-t0
    require(len(enc.latents)==1 and enc.latents[0].shape==(2048,128)
        and bool(torch.isfinite(enc.latents[0]).all()),'native latent ABI')
    z=enc.latents[0].detach().cpu().contiguous().clone()
    t0=time.perf_counter()
    state=pipe.decode(enc,lape=signals,batch_size=1).state_dict
    decode_seconds=time.perf_counter()-t0
    reconstruction=trained.load_material(state)
    material={'window_000':z}
    if not cold:
        save_file({k:v.detach().cpu().contiguous().clone() for k,v in state.items()},str(out/'reconstructed.safetensors'))
        save_file(material,str(out/'latents.safetensors'))
    else:
        saved=load_file(str(out/'reconstructed.safetensors'))
        latent=load_file(str(out/'latents.safetensors'))
        require(ref.state_digest(saved)==ref.state_digest(state) and ref.state_digest(latent)==ref.state_digest(material),'cold reconstruction/latent exact')
        replay=pipe.decode(EncodedModel(latents=[latent['window_000']],state_dict=source_state),lape=signals,batch_size=1).state_dict
        require(ref.state_digest(replay)==ref.state_digest(state),'saved latent decode exact')
    results=trained.evaluate(original,reconstruction)
    # Previously exposed identical dev352 cohorts; no new qualification.
    for split,rows in results.items():
        expected=r['results'][split]['original']
        actual=rows['original']
        require(all(actual[k]==expected[k] for k in ('input_sha256','target_sha256','predicted','correct','rows')),'same reference behavior and cohorts')
    require(ref.state_digest(original.state_dict())==source_hash==r['original_state_sha256']
        and ref.state_digest(pipe.model.state_dict())==before,'frozen source and Theta')
    report=dict(contract=CONTRACT,status='COMPLETED',variant=variant,revision=spec['revision'],
        code_revision=discovery.CODE,precision=precision,device=device,torch=torch.__version__,
        hip=torch.version.hip,cuda=torch.version.cuda,theta_parameters=sum(p.numel() for p in pipe.model.parameters()),
        theta_state_sha256=before,original_state_sha256=source_hash,reconstructed_state_sha256=ref.state_digest(state),
        latent_state_sha256=ref.state_digest(material),lape=receipt,results=results,
        weight_metrics={k:ref.metrics(source_state[k],state[k]) for k in trained.SCHEMA},
        retrospective_retention_metrics=trained.result_gate(results),
        material_sha256={n:discovery.sha(out/n) for n in ('reconstructed.safetensors','latents.safetensors')},
        source_and_theta_unchanged=True,training_steps=0,retrospective_only=True,
        admission=False,assimilation_pass=False,semantic_gain_pass=False)
    timing=dict(load_seconds=load_seconds,encode_seconds=encode_seconds,decode_seconds=decode_seconds)
    if device=='cuda':timing['peak_allocated_bytes']=torch.cuda.max_memory_allocated()
    else:
        try:
            import resource
            timing['peak_rss_kib']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        except ImportError:pass
    return report,timing


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('prepare','run','cold'))
    p.add_argument('--variant',required=True,choices=('200M','3B'))
    p.add_argument('--snapshot-file',required=True,type=Path)
    p.add_argument('--prior',type=Path);p.add_argument('--output',type=Path)
    p.add_argument('--precision',choices=('bf16','fp32'));p.add_argument('--device',choices=('cpu','cuda'))
    a=p.parse_args()
    if a.phase=='prepare':
        prepare(a.variant,a.snapshot_file);return
    require(all(x is not None for x in (a.prior,a.output,a.precision,a.device)),'explicit run arguments')
    spec=specification(a.variant);receipt=discovery.read(a.snapshot_file)
    require(receipt['variant']==a.variant and receipt['revision']==spec['revision'],'prepared source binding')
    path=Path(receipt['path'])
    if a.phase=='run':
        a.output.mkdir(parents=True,exist_ok=False)
        r,t=evaluate(path,spec,a.variant,a.device,a.precision,a.prior,a.output,False)
        discovery.dump(a.output/'report.json',r);discovery.dump(a.output/'timing.json',t)
    else:
        saved=discovery.read(a.output/'report.json')
        r,t=evaluate(path,spec,a.variant,a.device,a.precision,a.prior,a.output,True)
        exact=r==saved
        discovery.dump(a.output/'cold.json',dict(cold_exact=exact,training_steps=0,
            report_sha256=discovery.sha(a.output/'report.json'),actual=r))
        discovery.dump(a.output/'cold-timing.json',t)
        require(exact,'cold exact same precision and backend')


if __name__=='__main__':main()
