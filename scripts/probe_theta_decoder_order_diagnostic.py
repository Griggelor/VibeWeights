"""dev381: diagnose exact decoder-only mismatch without trained original tensors."""
import argparse
import os
import platform
from pathlib import Path
import probe_theta3b_phi_latent_bundle as bundle
import probe_theta3b_phi_reconstruction as old
import probe_theta3b_phi_scale_normalization as norm
import probe_phi_normalized_native_confirmation as full
abi=old.abi
ref=old.ref
discovery=old.discovery
size=old.size
require=old.require
CONTRACT='dev381-theta-decoder-order-diagnostic-v1'
ARMS=('a','b-control')
NEGATIVE={
 'a':{'report.json':'b1e2c8b70490643aaead3bd889dcdfba8efe6a4d805eb885222f4967667ad97c','restored.safetensors':'4c4e50b262dbdb25c65b656ac6def2d75ed4f61473e6940be21b4a83ddc6eccb'},
 'b-control':{'report.json':'8a0c87bb46fb41b30c1aca5cf512f62f75772afe4026d703e53597c15f86c355','restored.safetensors':'51ac539cec4f4b3627fa9411c40916bafd70b7e989b286f02213507e3b9691c7'}}
MANIFEST={'a':'cc9b60cf2ff7746361b46aae712e02b75a6356b0216bfdd88377b77538756b85',
          'b-control':'d111515b7b7e65d4ba4c0021e9c3feaa0210bf116d20b085e2eb4a0f17b44845'}
ORDER=('fresh','repeat_sentinel','after_neutral_encode','after_direct_decode')

def cpu_receipt():
    import torch
    info=Path('/proc/cpuinfo').read_text() if Path('/proc/cpuinfo').exists() else ''
    keys=('vendor_id','model name','cpu family','model','stepping','flags')
    row={}
    for line in info.splitlines():
        if not line.strip() and row:break
        if ':' in line:
            k,v=line.split(':',1)
            if k.strip() in keys:row[k.strip()]=v.strip()
    return dict(platform=platform.platform(),cpu=row,torch=torch.__version__,threads=torch.get_num_threads(),
        interop_threads=torch.get_num_interop_threads(),capability=torch.backends.cpu.get_cpu_capability(),
        mkldnn_enabled=torch.backends.mkldnn.enabled,torch_build=torch.__config__.show())

def exact_negative(folder,arm):
    from safetensors.torch import load_file
    p=NEGATIVE[arm]
    require(set(x.name for x in folder.iterdir())==set(p)
        and all(discovery.sha(folder/n)==h for n,h in p.items()),'exact failed dev379 artifact')
    r=discovery.read(folder/'report.json')
    require(r['contract']==bundle.CONTRACT and r['status']=='RESTORE_MISMATCH'
        and r['arm']==arm and not r['matches_historical_candidate'] and not r['admission']
        and r['expected_state_sha256']==bundle.EXPECTED[arm][2]
        and r['restored_file_sha256']==p['restored.safetensors'],'negative historical gate preserved')
    s=abi.canonical(load_file(str(folder/'restored.safetensors')))
    require(ref.state_digest(s)==r['restored_state_sha256'],'exact failed state')
    return s,r

def compare(a,b):
    import torch
    m=old.weight_metrics(a,b)
    m['unequal_values']={k:int(a[k].ne(b[k]).sum()) for k in abi.ORDER}
    m['exact']=all(torch.equal(a[k],b[k]) for k in abi.ORDER)
    return m

def execute(snapshot,packed,history,negative,arm,out):
    import torch
    from safetensors.torch import load_file,save_file
    from theta.pipeline_weight_space import EncodedModel
    require(os.environ.get('HF_HUB_OFFLINE')=='1' and os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline mode')
    torch.set_num_threads(2);torch.manual_seed(381);torch.use_deterministic_algorithms(True)
    require(discovery.sha(packed/'manifest.json')==MANIFEST[arm],'exact packaged manifest')
    m,z,scales,signals=bundle.load_bundle(packed,arm)
    p=full.PINS[arm]
    require(all(discovery.sha(history/n)==h for n,h in p.items()),'exact dev373 historical comparison')
    r,c=old.pinned_report(history,p)
    require(r['contract']==norm.CONTRACT and r['arm']==arm and not r['admission']
        and r['result']['normalized']['reconstructed_state_sha256']==bundle.EXPECTED[arm][2],
        'exact historical normalized control')
    historical=abi.canonical(load_file(str(history/'normalized-reconstructed.safetensors')))
    require(ref.state_digest(historical)==bundle.EXPECTED[arm][2],'historical candidate state')
    prior_bad,prior_receipt=exact_negative(negative,arm)
    direct=load_file(str(history/'direct-latents.safetensors'))
    require(ref.state_digest(direct)==r['result']['direct']['latent_state_sha256']
        and set(direct)==set(z),'exact preceding direct latent control')
    spec=size.specification('3B');snap=discovery.read(snapshot)
    require(snap['variant']=='3B' and snap['revision']==spec['revision'],'pinned snapshot')
    pipe=size.load(Path(snap['path']),spec,'cpu','bf16')
    before=ref.state_digest(pipe.model.state_dict())
    require(before==bundle.THETA_STATE,'same frozen Theta')
    out.mkdir(parents=True,exist_ok=False)
    states={};receipts={};aux={}
    def decode(latents,template,scale):
        require(old.checked_windows(pipe,template,signals,m,False)==m['window_signal_sha256'],'exact layout/signals')
        raw=pipe.decode(EncodedModel(latents=[latents[f'window_{i:03d}'] for i in range(3)],state_dict=template),
            lape=signals,batch_size=1).state_dict
        abi.check_order(raw);raw=abi.canonical(raw)
        return norm.transform(raw,scale,inverse=True)
    for name in ORDER:
        if name=='after_neutral_encode':
            neutral=old.native_model(abi.template(0.))
            enc=pipe.encode(neutral,lape=signals,batch_size=1)
            require(len(enc.latents)==3,'neutral encoder full windows')
            aux['neutral_latent_hashes']=[ref.vector_digest(t) for t in enc.latents]
        elif name=='after_direct_decode':
            d=decode(direct,abi.template(0.),{k:1. for k in abi.ORDER})
            aux['direct_state_sha256']=ref.state_digest(d)
            aux['direct_matches_historical']=aux['direct_state_sha256']==r['result']['direct']['reconstructed_state_sha256']
        t=abi.template(.375 if name=='repeat_sentinel' else 0.)
        state=decode(z,t,scales);states[name]=state
        f=out/(name+'.safetensors');save_file({k:v.contiguous().clone() for k,v in state.items()},str(f))
        receipts[name]=dict(state_sha256=ref.state_digest(state),file_sha256=discovery.sha(f),
            historical=compare(historical,state),failed_restore=compare(prior_bad,state),
            first=compare(states['fresh'],state))
        print(arm,name,receipts[name]['historical']['overall']['relative_l2'],flush=True)
    require(ref.state_digest(pipe.model.state_dict())==before,'frozen Theta')
    discovery.dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',arm=arm,
        backend=cpu_receipt(),theta_state_sha256=before,sequence=list(ORDER),results=receipts,aux=aux,
        prior_failed_report_sha256=NEGATIVE[arm]['report.json'],historical_report_sha256=p['report.json'],
        historical_exact_any=any(v['historical']['exact'] for v in receipts.values()),
        all_same_process_exact=all(v['first']['exact'] for v in receipts.values()),
        original_trained_weights_supplied=False,historical_candidate_only_for_comparison=True,
        historical_gate_waived=False,decoder_only_qualification=False,training_steps=0,admission=False))

def main():
    p=argparse.ArgumentParser()
    for k in ('snapshot-file','bundle','history','negative','output'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--arm',choices=ARMS,required=True)
    a=p.parse_args();execute(a.snapshot_file,a.bundle,a.history,a.negative,a.arm,a.output)
if __name__=='__main__':main()
