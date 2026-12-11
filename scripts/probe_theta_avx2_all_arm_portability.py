"""dev393: remaining three prospective decoder-only CPU-profile parity arms."""
import argparse
import importlib.util
import os
from pathlib import Path
import probe_theta3b_phi_latent_bundle as bundle
import probe_theta3b_phi_reconstruction as old
import probe_theta3b_phi_scale_normalization as norm
import probe_theta_decoder_order_diagnostic as diagnostic
import probe_phi_avx2_sequence_gradient_parity as profile
abi=old.abi
ref=old.ref
discovery=old.discovery
size=old.size
require=old.require
CONTRACT='dev393-theta-avx2-all-arm-portability-v1'
ARMS=('a','b','a-control')
MANIFESTS={'a':'cc9b60cf2ff7746361b46aae712e02b75a6356b0216bfdd88377b77538756b85',
    'b':'5b20f4879423610ad2f896b574c804fa3df3417d6b0ed8e4ef6d6fa930f6e265',
    'a-control':'dbf54bfd47a2e2ebee2aad682b1f3ac971609d1b631198fb42e4c8891293fb75'}
PRIOR='1f7d9e5aa1b013e762e3664a439a1f32183de5a162e3a165cd09054ad1447149'
NATIVE='9c12aa626d20143795d0f48aa4335bb969646338935c57142845e1a1fcda8c05'

def prior(folder):
    a=folder/'aggregate'/'report.json';n=folder/'native'/'report.json'
    require(discovery.sha(a)==PRIOR and discovery.sha(n)==NATIVE,'exact independently audited dev389 confirmation')
    r=discovery.read(a);v=discovery.read(n)
    require(r['contract']=='dev389-theta-avx2-decoder-portability-v1'
        and r['status']=='COMPLETED' and r['arm']=='b-control'
        and r['exact'] and r['distinct_cpu_models'] and r['cross_cpu_profile_pass']
        and not any(r['historical_exact'].values()) and not r['historical_gate_waived']
        and not r['admission'] and r['training_steps']==0
        and v['native_only_exact'] and not v['theta_installed'] and not v['source_weights_supplied']
        and v['aggregate_sha256']==PRIOR and v['restored_state_sha256']==r['states']['one']
        and not v['admission'] and v['training_steps']==0,'bounded prior portable candidate, no historical waiver')

def decode(snapshot,packed,negative,replica,out,arm):
    import torch
    from safetensors.torch import save_file
    from theta.pipeline_weight_space import EncodedModel
    profile.verify_profile();prior(negative)
    torch.set_num_threads(2);torch.manual_seed(389);torch.use_deterministic_algorithms(True)
    require(discovery.sha(packed/'manifest.json')==MANIFESTS[arm],'exact latent-only bundle')
    m,z,scales,signals=bundle.load_bundle(packed,arm)
    spec=size.specification('3B');snap=discovery.read(snapshot)
    require(snap['variant']=='3B' and snap['revision']==spec['revision'],'pinned snapshot')
    pipe=size.load(Path(snap['path']),spec,'cpu','bf16')
    before=ref.state_digest(pipe.model.state_dict())
    require(before==bundle.THETA_STATE,'exact frozen Theta')
    states=[]
    for fill in (0.,.375):
        template=abi.template(fill)
        h=old.checked_windows(pipe,template,signals,m,False)
        require(h==m['window_signal_sha256'],'exact schema and LAPE binding')
        raw=pipe.decode(EncodedModel(latents=[z[f'window_{i:03d}'] for i in range(3)],state_dict=template),
            lape=signals,batch_size=1).state_dict
        abi.check_order(raw);state=norm.transform(abi.canonical(raw),scales,inverse=True)
        require(ref.state_digest(pipe.model.state_dict())==before,'frozen Theta')
        states.append(state)
    state=states[0]
    exact=all(torch.equal(t,states[1][k]) for k,t in state.items())
    h=ref.state_digest(state);old.native_model(state)
    out.mkdir(parents=True,exist_ok=False)
    f=out/'restored.safetensors'
    save_file({k:t.contiguous().clone() for k,t in state.items()},str(f))
    discovery.dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',arm=arm,
        profile=profile.PROFILE,theta_revision=spec['revision'],theta_state_sha256=before,
        bundle_manifest_sha256=MANIFESTS[arm],bundle_file_sha256=m['files'],prior_portability_sha256=PRIOR,
        restored_state_sha256=h,restored_file_sha256=discovery.sha(f),
        same_process_zero_sentinel_exact=exact,readout=bundle.readout(state),
        historical_expected_state_sha256=bundle.EXPECTED[arm][2],historical_exact=h==bundle.EXPECTED[arm][2],
        original_source_weights_supplied=False,encoder_executed=False,training_steps=0,
        historical_gate_waived=False,source_rule_gate_pass=False,assimilation_pass=False,admission=False))
    discovery.dump(out/'backend.json',dict(replica=replica,**diagnostic.cpu_receipt()))
    require(exact,'same-process decoder mismatch')

def load_result(d,arm):
    from safetensors.torch import load_file
    require(set(p.name for p in d.iterdir())=={'report.json','backend.json','restored.safetensors'},'exact result members')
    r=discovery.read(d/'report.json');b=discovery.read(d/'backend.json')
    require(r['contract']==CONTRACT and r['status']=='COMPLETED' and r['arm']==arm
        and r['profile']==profile.PROFILE and r['theta_state_sha256']==bundle.THETA_STATE
        and r['theta_revision']==size.specification('3B')['revision']
        and r['bundle_manifest_sha256']==MANIFESTS[arm] and r['bundle_file_sha256']==bundle.pins(arm)
        and r['prior_portability_sha256']==PRIOR and r['same_process_zero_sentinel_exact']
        and b['capability']=='AVX2' and not r['original_source_weights_supplied']
        and not r['encoder_executed'] and not r['historical_gate_waived'] and not r['admission']
        and r['training_steps']==0 and r['restored_file_sha256']==discovery.sha(d/'restored.safetensors'),
        'exact decoder result')
    s=abi.canonical(load_file(str(d/'restored.safetensors')))
    require(ref.state_digest(s)==r['restored_state_sha256'],'exact restored state')
    return r,b,s

def aggregate(folder,out,arm):
    import torch
    require(set(p.name for p in folder.iterdir())=={'one','two'},'two isolated decoder jobs')
    a,ba,x=load_result(folder/'one',arm);b,bb,y=load_result(folder/'two',arm)
    require(ba['replica']=='one' and bb['replica']=='two','replica binding')
    exact=all(torch.equal(t,y[k]) for k,t in x.items()) and a==b
    distinct=ba['cpu'].get('model name')!=bb['cpu'].get('model name')
    out.mkdir(parents=True,exist_ok=False)
    discovery.dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',arm=arm,profile=profile.PROFILE,
        report_sha256={k:discovery.sha(folder/k/'report.json') for k in ('one','two')},
        backends={'one':ba,'two':bb},states={'one':a['restored_state_sha256'],'two':b['restored_state_sha256']},
        exact=exact,distinct_cpu_models=distinct,cross_cpu_profile_pass=exact and distinct,
        relative_l2=old.weight_metrics(x,y)['overall']['relative_l2'],
        historical_exact={'one':a['historical_exact'],'two':b['historical_exact']},
        historical_gate_waived=False,training_steps=0,admission=False))
    require(exact,'prospective decoder-only profile mismatch')

def native_only(restored,aggregate_dir,out,arm):
    import torch
    profile.verify_profile()
    require(importlib.util.find_spec('theta') is None,'separate native-only environment')
    torch.set_num_threads(2);torch.manual_seed(389);torch.use_deterministic_algorithms(True)
    r,b,state=load_result(restored,arm)
    a=discovery.read(aggregate_dir/'report.json')
    require(a['contract']==CONTRACT and a['exact'] and a['report_sha256']['one']==discovery.sha(restored/'report.json')
        and a['states']['one']==r['restored_state_sha256'] and not a['historical_gate_waived'] and not a['admission'],
        'exact prospective profile gate')
    actual=bundle.readout(state);exact=actual==r['readout']
    out.mkdir(parents=True,exist_ok=False)
    discovery.dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',arm=arm,
        restored_state_sha256=r['restored_state_sha256'],aggregate_sha256=discovery.sha(aggregate_dir/'report.json'),
        native_only_exact=exact,readout=actual,backend=diagnostic.cpu_receipt(),
        theta_installed=False,source_weights_supplied=False,training_steps=0,
        historical_gate_waived=False,admission=False))
    require(exact,'native-only profile mismatch')

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('decode','aggregate','native'))
    for k in ('snapshot-file','bundle','negative','material','restored','aggregate','output'):
        p.add_argument('--'+k,type=Path)
    p.add_argument('--replica',choices=('one','two'))
    p.add_argument('--arm',required=True,choices=ARMS)
    a=p.parse_args();require(a.output is not None,'explicit output')
    if a.phase=='decode':
        require(all(v is not None for v in (a.snapshot_file,a.bundle,a.negative,a.replica)),'decoder-only dependencies')
        decode(a.snapshot_file,a.bundle,a.negative,a.replica,a.output,a.arm)
    elif a.phase=='aggregate':aggregate(a.material,a.output,a.arm)
    else:native_only(a.restored,a.aggregate,a.output,a.arm)
if __name__=='__main__':main()
