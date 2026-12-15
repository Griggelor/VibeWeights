"""New same-host reference+functional fit experiment, not historical dev351 replay."""
import argparse
import json
import os
from pathlib import Path
import torch
from safetensors.torch import load_file,save_file
import probe_theta_reference_roundtrip as ref
import probe_theta_source_compatibility as discovery
import probe_theta_latent_functional_learning as dev351

CONTRACT='dev351-distinct-same-host-functional-fit-v1'
def pins(path):
    ref.require(set(p.name for p in path.iterdir())==set(dev351.PINS),'fresh reference exact member set')
    return {n:discovery.sha(path/n) for n in sorted(dev351.PINS)}

def fresh_dependency(prior,historical):
    # Historical reference remains independently pinned, never substituted.
    old,old_source,_,_,old_lape=dev351.dependency(historical)
    current=pins(prior)
    r=discovery.read(prior/'report.json');c=discovery.read(prior/'cold.json')
    ref.require(r['contract']==ref.CONTRACT and r['status']=='COMPLETED'
        and r['source_and_theta_unchanged'] and r['reference_only']
        and r['training_steps']==0 and not r['admission']
        and c['cold_exact'] and c['actual']==r and c['report_sha256']==current['report.json'],
        'fresh reference exact same-host cold evidence')
    ref.require(r['theta_state_sha256']==old['theta_state_sha256']
        and r['source_state_sha256']==old['source_state_sha256']
        and r['lape']==old['lape'] and r['pins']==old['pins'] and r['code_revision']==old['code_revision'],
        'same frozen checkpoint, source, code and authentic LAPE')
    ref.require(all(current[n]==h for n,h in r['material_sha256'].items()),'fresh reference saved byte pins')
    source=load_file(str(prior/'source.safetensors'));decoded=load_file(str(prior/'reconstructed.safetensors'))
    latent=load_file(str(prior/'latents.safetensors'));lape=load_file(str(prior/'lape.safetensors'))
    ref.validate(source,decoded)
    ref.require(set(latent)=={'window_000'} and set(lape)=={'lape'} and latent['window_000'].shape==(2048,128)
        and bool(torch.isfinite(latent['window_000']).all())
        and ref.state_digest(source)==r['source_state_sha256']==ref.state_digest(old_source)
        and ref.state_digest(decoded)==r['reconstructed_state_sha256']
        and ref.state_digest(latent)==r['latent_state_sha256']
        and ref.vector_digest(lape['lape'])==r['lape']['sha256'] and torch.equal(lape['lape'],old_lape),
        'fresh exact saved material binding')
    return current,r,source,decoded,latent['window_000'],lape['lape']

def setup(path,prior,historical):
    torch.set_num_threads(2);torch.manual_seed(351);torch.use_deterministic_algorithms(True)
    ref.require(os.environ.get('HF_HUB_OFFLINE')=='1' and os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline mode')
    current,r,s,w,z,v=fresh_dependency(prior,historical)
    pipe=ref.load(path);before=ref.state_digest(pipe.model.state_dict())
    ref.require(before==r['theta_state_sha256'],'exact frozen theta identity')
    authentic,_=ref.authentic_lape(path);ref.require(torch.equal(authentic,v),'authentic LAPE')
    decode,active=dev351.decoder(pipe,s,v)
    with torch.no_grad():initial=decode(z)
    ref.require(torch.equal(initial,w[ref.KEY]),'new same-host differentiable decoder exact parity')
    return current,pipe,before,s[ref.KEY],w[ref.KEY],z,decode,active

def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('run','cold'))
    for k in ('snapshot-file','prior','historical','output'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    path=Path(a.snapshot_file.read_text(encoding='utf-8').strip())
    current,pipe,before,source,w0,z0,decode,active=setup(path,a.prior,a.historical)
    if a.phase=='run':
        a.output.mkdir(parents=True,exist_ok=False)
        x,y=dev351.make_data(source,'practice')
        m,steps,scales=dev351.train(decode,active,z0,w0,x,y)
        save_file(m,str(a.output/'material.safetensors'))
        receipt=dict(contract=CONTRACT,fresh_prior_pins=current,historical_prior_pins=dev351.PINS,
            training_steps=2*dev351.STEPS,steps=steps,step_scales=scales,step_fraction=dev351.STEP_FRACTION,
            practice_input_sha256=ref.vector_digest(x),practice_target_sha256=ref.vector_digest(y),
            material_sha256=discovery.sha(a.output/'material.safetensors'))
        discovery.dump(a.output/'preheld.json',receipt)
        report=dict(contract=CONTRACT,status='COMPLETED',fresh_prior_pins=current,historical_prior_pins=dev351.PINS,
            historical_dev351_reproduced=False,original_gate_changed=False,training_steps=2*dev351.STEPS,
            preheld_sha256=discovery.sha(a.output/'preheld.json'),
            **dev351.finish(pipe,before,source,w0,z0,decode,active,m))
        discovery.dump(a.output/'report.json',report)
        print(json.dumps({k:report[k] for k in ('contract','training_steps','fresh_prior_pins','measurements','admission')},sort_keys=True))
    else:
        saved=discovery.read(a.output/'report.json');receipt=discovery.read(a.output/'preheld.json')
        ref.require(saved['contract']==receipt['contract']==CONTRACT and saved['fresh_prior_pins']==receipt['fresh_prior_pins']==current
            and saved['historical_prior_pins']==receipt['historical_prior_pins']==dev351.PINS
            and saved['preheld_sha256']==discovery.sha(a.output/'preheld.json')
            and receipt['material_sha256']==discovery.sha(a.output/'material.safetensors'),'new exact cold pins')
        m=load_file(str(a.output/'material.safetensors'))
        actual=dev351.finish(pipe,before,source,w0,z0,decode,active,m)
        exact=all(saved[k]==v for k,v in actual.items())
        discovery.dump(a.output/'cold.json',dict(contract=CONTRACT,cold_exact=exact,training_steps=0,
            report_sha256=discovery.sha(a.output/'report.json'),actual=actual,
            historical_dev351_reproduced=False,original_gate_changed=False))
        ref.require(exact,'new same-host exact cold functional recovery')

if __name__=='__main__':main()
