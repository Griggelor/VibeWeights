"""dev389: prospective decoder-only CPU profile parity with native-only replay."""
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
CONTRACT='dev389-theta-avx2-decoder-portability-v1'
ARM='b-control'
MANIFEST=diagnostic.MANIFEST[ARM]
PRIOR='9414827b66da9b24da33d7c30dd9938c1db6f83480361153e4a39a5efc464314'

def prior(folder):
    require(discovery.sha(folder/'report.json')==PRIOR,'exact independently audited dev381 first diagnostic')
    r=discovery.read(folder/'report.json')
    require(r['contract']==diagnostic.CONTRACT and r['status']=='COMPLETED' and r['arm']==ARM
        and r['all_same_process_exact'] and not r['historical_exact_any'] and not r['historical_gate_waived']
        and not r['admission'] and r['training_steps']==0,'preserve historical decoder mismatch')

def decode(snapshot,packed,negative,replica,out):
    import torch
    from safetensors.torch import save_file
    from theta.pipeline_weight_space import EncodedModel
    profile.verify_profile();prior(negative)
    torch.set_num_threads(2);torch.manual_seed(389);torch.use_deterministic_algorithms(True)
    require(discovery.sha(packed/'manifest.json')==MANIFEST,'exact latent-only bundle')
    m,z,scales,signals=bundle.load_bundle(packed,ARM)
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
    discovery.dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',arm=ARM,
        profile=profile.PROFILE,theta_revision=spec['revision'],theta_state_sha256=before,
        bundle_manifest_sha256=MANIFEST,bundle_file_sha256=m['files'],prior_diagnostic_sha256=PRIOR,
        restored_state_sha256=h,restored_file_sha256=discovery.sha(f),
        same_process_zero_sentinel_exact=exact,readout=bundle.readout(state),
        historical_expected_state_sha256=bundle.EXPECTED[ARM][2],historical_exact=h==bundle.EXPECTED[ARM][2],
        original_source_weights_supplied=False,encoder_executed=False,training_steps=0,
        historical_gate_waived=False,source_rule_gate_pass=False,assimilation_pass=False,admission=False))
    discovery.dump(out/'backend.json',dict(replica=replica,**diagnostic.cpu_receipt()))
    require(exact,'same-process decoder mismatch')

def load_result(d):
    from safetensors.torch import load_file
    require(set(p.name for p in d.iterdir())=={'report.json','backend.json','restored.safetensors'},'exact result members')
    r=discovery.read(d/'report.json');b=discovery.read(d/'backend.json')
    require(r['contract']==CONTRACT and r['status']=='COMPLETED' and r['arm']==ARM
        and r['profile']==profile.PROFILE and r['theta_state_sha256']==bundle.THETA_STATE
        and r['theta_revision']==size.specification('3B')['revision']
        and r['bundle_manifest_sha256']==MANIFEST and r['bundle_file_sha256']==bundle.pins(ARM)
        and r['prior_diagnostic_sha256']==PRIOR and r['same_process_zero_sentinel_exact']
        and b['capability']=='AVX2' and not r['original_source_weights_supplied']
        and not r['encoder_executed'] and not r['historical_gate_waived'] and not r['admission']
        and r['training_steps']==0 and r['restored_file_sha256']==discovery.sha(d/'restored.safetensors'),
        'exact decoder result')
    s=abi.canonical(load_file(str(d/'restored.safetensors')))
    require(ref.state_digest(s)==r['restored_state_sha256'],'exact restored state')
    return r,b,s

def aggregate(folder,out):
    import torch
    require(set(p.name for p in folder.iterdir())=={'one','two'},'two isolated decoder jobs')
    a,ba,x=load_result(folder/'one');b,bb,y=load_result(folder/'two')
    require(ba['replica']=='one' and bb['replica']=='two','replica binding')
    exact=all(torch.equal(t,y[k]) for k,t in x.items()) and a==b
    distinct=ba['cpu'].get('model name')!=bb['cpu'].get('model name')
    out.mkdir(parents=True,exist_ok=False)
    discovery.dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',arm=ARM,profile=profile.PROFILE,
        report_sha256={k:discovery.sha(folder/k/'report.json') for k in ('one','two')},
        backends={'one':ba,'two':bb},states={'one':a['restored_state_sha256'],'two':b['restored_state_sha256']},
        exact=exact,distinct_cpu_models=distinct,cross_cpu_profile_pass=exact and distinct,
        relative_l2=old.weight_metrics(x,y)['overall']['relative_l2'],
        historical_exact={'one':a['historical_exact'],'two':b['historical_exact']},
        historical_gate_waived=False,training_steps=0,admission=False))
    require(exact,'prospective decoder-only profile mismatch')

def native_only(restored,aggregate_dir,out):
    import torch
    profile.verify_profile()
    require(importlib.util.find_spec('theta') is None,'separate native-only environment')
    torch.set_num_threads(2);torch.manual_seed(389);torch.use_deterministic_algorithms(True)
    r,b,state=load_result(restored)
    a=discovery.read(aggregate_dir/'report.json')
    require(a['contract']==CONTRACT and a['exact'] and a['report_sha256']['one']==discovery.sha(restored/'report.json')
        and a['states']['one']==r['restored_state_sha256'] and not a['historical_gate_waived'] and not a['admission'],
        'exact prospective profile gate')
    actual=bundle.readout(state);exact=actual==r['readout']
    out.mkdir(parents=True,exist_ok=False)
    discovery.dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',arm=ARM,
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
    a=p.parse_args();require(a.output is not None,'explicit output')
    if a.phase=='decode':
        require(all(v is not None for v in (a.snapshot_file,a.bundle,a.negative,a.replica)),'decoder-only dependencies')
        decode(a.snapshot_file,a.bundle,a.negative,a.replica,a.output)
    elif a.phase=='aggregate':aggregate(a.material,a.output)
    else:native_only(a.restored,a.aggregate,a.output)
if __name__=='__main__':main()
