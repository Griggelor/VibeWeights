"""dev400: prospective source-free Theta decoder with explicit FP64 attention."""
import argparse
import hashlib
import inspect
import json
import os
from pathlib import Path
import probe_theta_sdpa_reference_arithmetic as ref
import probe_theta_avx2_all_arm_portability as old
from probe_native_bootstrap_comparison import read,dump,require,sha_file,tensor_hash

CONTRACT='dev400-theta-fp64-attention-decoder-v1'
REFERENCE='1955290d656034628182f9df50c852002e17581e9fb52bbb33b4d78b6bc92cec'
PINS={'one':'a061df837e42021f7f47a0c7e9a37de7a5d34c252acbd9bb476e3a208ad033c2',
      'two':'5c9efe2a0d49fb2ce188602eff4d2f9dfd881d4317945c850603c584d0fbde26'}
ARM='b'
CALLS=42 # 14 decoder layers * three windows, twice with different schema-only templates
REPLICAS=('one','two')

def verify_profile():
    import torch
    require(all(os.environ.get(k)==v for k,v in ref.PROFILE.items()) and
        torch.backends.cpu.get_cpu_capability()=='AVX2' and torch.backends.mkl.is_available()
        and os.environ.get('HF_HUB_OFFLINE')=='1' and os.environ.get('TRANSFORMERS_OFFLINE')=='1',
        'explicit single-thread reference environment')
    torch.set_num_threads(1);torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True);torch.backends.mkldnn.enabled=False

def dependency(folder):
    p=folder/'aggregate'/'report.json';require(sha_file(p)==REFERENCE,'exact independently audited dev399 aggregate')
    a=read(p)
    require(a['contract']==ref.CONTRACT and a['status']=='COMPLETED' and a['profile']==ref.PROFILE
        and a['aggregate_sha256']==ref.AGG and a['receipts']==PINS and a['distinct_cpu_models']
        and a['within_reference_bound'] and a['bounded_bf16_reference_exact']
        and a['output_comparisons']['bf16']['exact'] and not a['full_decoder_qualified']
        and not a['theta_loaded'] and not a['model_executed'] and not a['admission'],
        'prior fixed actual-input result, not a decoder qualification')
    p=folder/'one'/'report.json'
    require(set(x.name for x in p.parent.iterdir())=={'report.json'} and sha_file(p)==PINS['one'],
        'exact reference first-input report only')
    x=read(p)
    require(x['contract']==ref.CONTRACT and x['replica']=='one' and x['within_reference_bound']
        and x['same_process_exact'] and x['profile']==ref.PROFILE,'actual input and rounded output pins')
    return x

def attention(q,k,v):
    # Same exact blockwise FP64 operations as qualified dev399 reference.
    # No fused BF16 attention or fallback.
    x,stages=ref.reference(q,k,v)
    return x.to(q.dtype),hashlib.sha256(json.dumps(stages,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def decode(snapshot,packed,qualified,reference,replica,out):
    import torch
    from torch.nn import functional as F
    from safetensors.torch import save_file
    from theta.pipeline_weight_space import EncodedModel
    import theta.model.gpt_transformer as upstream
    verify_profile();first=dependency(reference);old.prior(qualified)
    require(ref.old.blob(inspect.getfile(upstream))==ref.old.SOURCE_BLOB,'exact upstream attention source')
    require(sha_file(packed/'manifest.json')==old.MANIFESTS[ARM],'exact source-free B latent bundle')
    m,z,scales,signals=old.bundle.load_bundle(packed,ARM)
    spec=old.size.specification('3B');snap=old.discovery.read(snapshot)
    require(snap['variant']=='3B' and snap['revision']==spec['revision'],'pinned snapshot')
    pipe=old.size.load(Path(snap['path']),spec,'cpu','bf16')
    before=old.ref.state_digest(pipe.model.state_dict())
    require(before==old.bundle.THETA_STATE,'exact frozen Theta')
    names=[f'autoencoder.decoder.transformer.transformer.{i}.attn' for i in range(14)]
    modules=dict(pipe.model.named_modules())
    require(all(isinstance(modules[n],upstream.SelfAttention) for n in names),'exact 14 decoder attention sites')
    active=[];handles=[];receipts=[];states=[];original=F.scaled_dot_product_attention
    def pre(name):
        def hook(_m,_args):
            require(not active,'non-nested decoder attention');active.append(name)
        return hook
    def post(name):
        def hook(_m,_args,_out):
            require(active==[name],'exact active decoder attention');active.pop()
        return hook
    def sdpa(q,k,v,*args,**kwargs):
        # Fail closed on any other SDPA call rather than silently mixing profiles.
        require(len(active)==1 and not args and not kwargs,'pinned unmasked decoder SDPA only')
        require(q.shape==k.shape==v.shape and list(q.shape)==[1,24,2048,128]
            and q.dtype==k.dtype==v.dtype==torch.bfloat16,'actual full decoder attention ABI')
        y,stage=attention(q,k,v)
        receipt=dict(module=active[0],q=tensor_hash(q),k=tensor_hash(k),v=tensor_hash(v),
            rounded=tensor_hash(y),fp64_stage_receipts_sha256=stage)
        receipts.append(receipt)
        if len(receipts)%14==0:print('attention calls',len(receipts),flush=True)
        return y
    try:
        for name in names:
            handles.extend((modules[name].register_forward_pre_hook(pre(name)),modules[name].register_forward_hook(post(name))))
        F.scaled_dot_product_attention=sdpa
        for fill in (0.,.375):
            template=old.abi.template(fill)
            require(old.old.checked_windows(pipe,template,signals,m,False)==m['window_signal_sha256'],
                'exact schema and LAPE binding')
            raw=pipe.decode(EncodedModel(latents=[z[f'window_{i:03d}'] for i in range(3)],state_dict=template),
                lape=signals,batch_size=1).state_dict
            old.abi.check_order(raw);state=old.norm.transform(old.abi.canonical(raw),scales,inverse=True)
            require(old.ref.state_digest(pipe.model.state_dict())==before,'frozen Theta')
            states.append(state)
            require(len(receipts)==len(states)*CALLS and not active,'complete decoder attention calls')
    finally:
        F.scaled_dot_product_attention=original
        for h in handles:h.remove()
    require([r['module'] for r in receipts]==names*6,'exact repeated window/site order')
    same=all(torch.equal(t,states[1][k]) for k,t in states[0].items())
    same_receipts=receipts[:CALLS]==receipts[CALLS:]
    state=states[0];old.old.native_model(state)
    inputs_match=all(receipts[0][k]==first['input_hashes'][k] for k in ('q','k','v'))
    output_match=receipts[0]['rounded']==first['bf16_sha256']
    require(not inputs_match or output_match,'fixed actual input reference output parity')
    h=old.ref.state_digest(state)
    out.mkdir(parents=True,exist_ok=False);f=out/'restored.safetensors'
    save_file({k:t.contiguous().clone() for k,t in state.items()},str(f))
    dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',arm=ARM,replica=replica,
        profile=ref.PROFILE,reference_sha256=REFERENCE,reference_pins=PINS,
        theta_revision=spec['revision'],theta_state_sha256=before,bundle_manifest_sha256=old.MANIFESTS[ARM],
        bundle_file_sha256=m['files'],restored_state_sha256=h,restored_file_sha256=sha_file(f),
        same_process_zero_sentinel_exact=same,same_process_attention_receipts_exact=same_receipts,
        attention_receipts=receipts,first_historical_inputs_exact=inputs_match,first_reference_output_exact=output_match,
        readout=old.bundle.readout(state),backend=old.diagnostic.cpu_receipt(),
        historical_expected_state_sha256=old.bundle.EXPECTED[ARM][2],historical_exact=h==old.bundle.EXPECTED[ARM][2],
        original_source_weights_supplied=False,encoder_executed=False,training_steps=0,
        historical_gate_waived=False,source_rule_gate_pass=False,assimilation_pass=False,admission=False))
    require(same and same_receipts,'exact same-process complete decoder parity')

def load_result(d,name):
    import torch
    from safetensors.torch import load_file
    require(set(p.name for p in d.iterdir())=={'report.json','restored.safetensors'},'exact result members')
    r=read(d/'report.json')
    require(r['contract']==CONTRACT and r['status']=='COMPLETED' and r['arm']==ARM and r['replica']==name
        and r['profile']==ref.PROFILE and r['reference_sha256']==REFERENCE and r['reference_pins']==PINS
        and r['theta_state_sha256']==old.bundle.THETA_STATE and r['theta_revision']==old.size.specification('3B')['revision']
        and r['bundle_manifest_sha256']==old.MANIFESTS[ARM] and r['bundle_file_sha256']==old.bundle.pins(ARM)
        and r['same_process_zero_sentinel_exact'] and r['same_process_attention_receipts_exact']
        and len(r['attention_receipts'])==2*CALLS and r['attention_receipts'][:CALLS]==r['attention_receipts'][CALLS:]
        and r['backend']['capability']=='AVX2' and r['backend']['threads']==1 and not r['backend']['mkldnn_enabled']
        and not r['original_source_weights_supplied'] and not r['encoder_executed'] and not r['admission']
        and not r['historical_gate_waived'] and r['training_steps']==0
        and r['restored_file_sha256']==sha_file(d/'restored.safetensors'),'exact decoder result')
    s=old.abi.canonical(load_file(str(d/'restored.safetensors')))
    require(old.ref.state_digest(s)==r['restored_state_sha256'],'actual saved weight digest')
    return r,s

def aggregate(folder,out):
    import torch
    require(set(p.name for p in folder.iterdir())==set(REPLICAS),'both fixed independent decoders')
    a,x=load_result(folder/'one','one');b,y=load_result(folder/'two','two')
    exact=all(torch.equal(t,y[k]) for k,t in x.items())
    distinct=a['backend']['cpu']['model name']!=b['backend']['cpu']['model name']
    pairs=list(zip(a['attention_receipts'],b['attention_receipts']))
    counts={k:sum(v[k]!=w[k] for v,w in pairs) for k in ('module','q','k','v','rounded','fp64_stage_receipts_sha256')}
    first=next((i for i,(v,w) in enumerate(pairs) if any(v[k]!=w[k] for k in ('module','q','k','v','rounded'))),None)
    readout=a['readout']==b['readout']
    out.mkdir(parents=True,exist_ok=False)
    dump(out/'report.json',dict(contract=CONTRACT,status='COMPLETED',arm=ARM,profile=ref.PROFILE,
        reference_sha256=REFERENCE,receipts={k:sha_file(folder/k/'report.json') for k in REPLICAS},
        states={'one':a['restored_state_sha256'],'two':b['restored_state_sha256']},backends={'one':a['backend'],'two':b['backend']},
        exact=exact,readout_exact=readout,distinct_cpu_models=distinct,attention_difference_counts=counts,
        first_bf16_attention_difference=first,relative_l2=old.old.weight_metrics(x,y)['overall']['relative_l2'],
        cross_cpu_decoder_profile_pass=exact and readout and distinct,
        historical_exact={'one':a['historical_exact'],'two':b['historical_exact']},
        native_only_replay_completed=False,historical_gate_waived=False,training_steps=0,admission=False))
    require(exact and readout,'prospective decoder state/readout parity')

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('decode','aggregate'))
    for k in ('snapshot-file','bundle','qualified','reference','material','output'):p.add_argument('--'+k,type=Path)
    p.add_argument('--replica',choices=REPLICAS)
    a=p.parse_args();require(a.output is not None,'explicit output')
    if a.phase=='decode':decode(a.snapshot_file,a.bundle,a.qualified,a.reference,a.replica,a.output)
    else:aggregate(a.material,a.output)
if __name__=='__main__':main()
