"""Read-only diagnostic of dev351 initial decoder parity across saved dev348 materials."""
import argparse
import hashlib
import json
import os
import platform
import tempfile
import zipfile
from pathlib import Path
import torch
from safetensors.torch import load_file
from theta.pipeline_weight_space import EncodedModel
import probe_theta_reference_roundtrip as ref
import probe_theta_latent_functional_learning as dev351
import probe_theta_source_compatibility as discovery

PINS={
    'original':'afeeb54261a29e7214673163b601e01a0002259464b123f788d9d1cc79f4e805',
    'combined':'4c3864c646ef83a18ab4df7ae18ee4e0e3be713ad5ac5fb4f74ffc04bc60f729',
}
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def extract(path,out,kind):
    ref.require(sha(path)==PINS[kind],'pinned original archive '+kind)
    with zipfile.ZipFile(path) as z:
        ref.require(z.testzip() is None and set(z.namelist())==set(dev351.PINS),'exact reference archive member set')
        for n in dev351.PINS:(out/n).write_bytes(z.read(n))
    if kind=='original':return dev351.dependency(out)
    r=discovery.read(out/'report.json');c=discovery.read(out/'cold.json')
    ref.require(r['contract']==ref.CONTRACT and r['status']=='COMPLETED'
        and r['source_and_theta_unchanged'] and r['reference_only']
        and r['training_steps']==0 and not r['admission']
        and c['cold_exact'] and c['actual']==r and c['report_sha256']==sha(out/'report.json'),
        'combined reference completed and exact cold')
    ref.require(all(sha(out/n)==h for n,h in r['material_sha256'].items()),'combined material file pins')
    source=load_file(str(out/'source.safetensors')); decoded=load_file(str(out/'reconstructed.safetensors'))
    latent=load_file(str(out/'latents.safetensors')); lape=load_file(str(out/'lape.safetensors'))
    ref.validate(source,decoded)
    ref.require(set(latent)=={'window_000'} and set(lape)=={'lape'} and latent['window_000'].shape==(2048,128)
        and bool(torch.isfinite(latent['window_000']).all())
        and ref.state_digest(source)==r['source_state_sha256']
        and ref.state_digest(decoded)==r['reconstructed_state_sha256']
        and ref.state_digest(latent)==r['latent_state_sha256']
        and ref.vector_digest(lape['lape'])==r['lape']['sha256'],'combined saved material binding')
    return r,source,decoded,latent['window_000'],lape['lape']

def diff(a,b):
    ref.require(a.shape==b.shape and a.dtype==b.dtype and bool(torch.isfinite(a).all()) and bool(torch.isfinite(b).all()),'tensor comparison ABI')
    delta=(a.double()-b.double()).abs()
    return dict(exact=torch.equal(a,b),different_values=int((a!=b).sum()),numel=a.numel(),
        max_abs=float(delta.max()),mean_abs=float(delta.mean()),reference_sha256=ref.vector_digest(a),
        candidate_sha256=ref.vector_digest(b))

def main():
    p=argparse.ArgumentParser()
    for k in ('original','combined','snapshot-file','output'):p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(351);torch.use_deterministic_algorithms(True)
    ref.require(os.environ.get('HF_HUB_OFFLINE')=='1' and os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline mode')
    path=Path(a.snapshot_file.read_text(encoding='utf-8').strip())
    with tempfile.TemporaryDirectory() as td:
        dirs={k:Path(td)/k for k in PINS}
        for v in dirs.values():v.mkdir()
        data={k:extract(getattr(a,k),dirs[k],k) for k in PINS}
        r0,s0,w0,z0,v0=data['original'];r1,s1,w1,z1,v1=data['combined']
        ref.require(ref.state_digest(s0)==ref.state_digest(s1) and torch.equal(v0,v1),'same original source and LAPE')
        pipe=ref.load(path);before=ref.state_digest(pipe.model.state_dict())
        ref.require(before==r0['theta_state_sha256']==r1['theta_state_sha256'],'exact frozen theta identity')
        authentic,_=ref.authentic_lape(path);ref.require(torch.equal(authentic,v0),'authentic bundled LAPE binding')
        comparisons={}
        for k,(r,s,w,z,v) in data.items():
            low,active=dev351.decoder(pipe,s,v)
            with torch.no_grad():
                low_result=low(z)
                high_result=pipe.decode(EncodedModel(latents=[z],state_dict=s),lape={ref.KEY:v},batch_size=1).state_dict[ref.KEY]
            comparisons[k]=dict(saved_vs_low=diff(w[ref.KEY],low_result),saved_vs_high=diff(w[ref.KEY],high_result),
                high_vs_low=diff(high_result,low_result),active_elements=int(active.sum()))
        ref.require(ref.state_digest(pipe.model.state_dict())==before and all(p.grad is None and not p.requires_grad for p in pipe.model.parameters()),'theta immutable')
        cpu=Path('/proc/cpuinfo')
        model=next((x.split(':',1)[1].strip() for x in cpu.read_text().splitlines() if x.startswith('model name')),None) if cpu.exists() else None
        report=dict(contract='dev351-decoder-parity-diagnostic-v1',archive_pins=PINS,theta_state_sha256=before,
            environment=dict(python=platform.python_version(),torch=torch.__version__,cpu_model=model,
                cpu_capability=torch.backends.cpu.get_cpu_capability(),threads=torch.get_num_threads(),
                aten=os.environ.get('ATEN_CPU_CAPABILITY'),onednn=os.environ.get('ONEDNN_MAX_CPU_ISA')),
            original_vs_combined_latent=diff(z0,z1),original_vs_combined_weight=diff(w0[ref.KEY],w1[ref.KEY]),
            decode_comparisons=comparisons,training_steps=0,original_gate_changed=False,admission=False)
        a.output.write_text(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+'\n',encoding='utf-8')
        print(json.dumps(report,sort_keys=True))

if __name__=='__main__':main()
