"""dev394: native function fidelity of independently portable Theta candidate."""
import argparse
import os
from pathlib import Path
import probe_phi_hybrid_native_pilot as pilot
import probe_theta3b_phi_scale_normalization as norm
import probe_theta3b_phi_reconstruction as old
import probe_phi_rule_causal_diagnosis as diag
from probe_native_bootstrap_comparison import load_candidate,model_hash,require,sha_file,dump,read,tensor_hash
from probe_phi_local_fact_acquisition import verify_transport,encode,model_args

import probe_phi_normalized_native_confirmation as full
import probe_theta_avx2_decoder_portability as portable
import probe_phi_avx2_sequence_gradient_parity as profile

CONTRACT='dev394-phi-portable-native-fidelity-v1'
ARM='b-control'
PINS=full.PINS
AGGREGATE='1f7d9e5aa1b013e762e3664a439a1f32183de5a162e3a165cd09054ad1447149'
NATIVE='9c12aa626d20143795d0f48aa4335bb969646338935c57142845e1a1fcda8c05'
PROMPTS=(
    'Respond with exactly the word lantern.',
    'Calculate 17 plus 26. Give only the numeral.',
    'Name a bird that cannot fly. Answer briefly.',
    'Is copper a metal or a plant? Use one word.',
    'Continue the pattern with one number: 2, 4, 8, 16,',
    'Which is larger, 54 or 63? Give just the number.',
    'Give the antonym of narrow in one word.',
    'What color is a ripe lemon? Answer with one word.',
)
ARMS=('base','zero','original','direct','normalized','portable')
CANDIDATES=ARMS[3:]+('zero',)
BUDGET=16

def material(prior,recon,restored,qualification,arm):
    from safetensors.torch import load_file
    require(arm==ARM,'fixed prospective candidate')
    pins=PINS[arm]
    require(set(p.name for p in recon.iterdir())==set(pins)
        and all(sha_file(recon/n)==h for n,h in pins.items()),'exact historical dev373 material')
    r,c=old.pinned_report(recon,pins)
    require(r['contract']==norm.CONTRACT and r['status']=='COMPLETED' and r['arm']==arm
        and r['source_and_theta_unchanged'] and not r['source_rule_gate_pass'] and not r['admission']
        and not r['diagnostic_gates']['normalized_relative_l2_at_most_half'],'preserve historical failed gate')
    original=old.abi.read_prior(prior)[arm+'.safetensors']
    require(old.ref.state_digest(original)==r['source_state_sha256'],'exact original trained adapter')
    states={'original':original}
    for k in ('direct','normalized'):
        fn=k+'-reconstructed.safetensors'
        require(r['material_sha256'][fn]==pins[fn],'report material pin')
        d=old.abi.canonical(load_file(str(recon/fn)))
        require(old.ref.state_digest(d)==r['result'][k]['reconstructed_state_sha256'],'state pin')
        states[k]=d
    a=qualification/'aggregate'/'report.json';n=qualification/'native'/'report.json'
    require(sha_file(a)==AGGREGATE and sha_file(n)==NATIVE,'exact independent portable confirmation')
    ar=read(a);nr=read(n)
    pr,b,state=portable.load_result(restored)
    require(ar['contract']==portable.CONTRACT and ar['arm']==arm and ar['cross_cpu_profile_pass']
        and ar['exact'] and ar['distinct_cpu_models'] and not ar['historical_gate_waived']
        and ar['report_sha256']['one']==sha_file(restored/'report.json') and b['replica']=='one'
        and ar['states']['one']==pr['restored_state_sha256']
        and nr['aggregate_sha256']==AGGREGATE and nr['restored_state_sha256']==pr['restored_state_sha256']
        and nr['native_only_exact'] and not nr['theta_installed'] and not nr['source_weights_supplied']
        and nr['readout']==pr['readout'] and not nr['admission'] and not pr['historical_exact'],
        'exact new candidate, independent from old failed historical state')
    states['portable']=state
    return states,dict(aggregate_sha256=AGGREGATE,native_sha256=NATIVE,
        restored_report_sha256=sha_file(restored/'report.json'),
        restored_file_sha256=pr['restored_file_sha256'],restored_state_sha256=pr['restored_state_sha256'],
        historical_normalized_state_sha256=r['result']['normalized']['reconstructed_state_sha256'],
        historical_gate_waived=False,source_sidecar_used=False)

def summarize(rows):
    informative=[r for r in rows if r['residual_error']['direct']['relative_l2'] is not None]
    def better(k,ref):
        return sum(r['residual_error'][k]['relative_l2']<r['residual_error'][ref]['relative_l2'] for r in informative)
    distinctive=[r for r in rows if r['arms']['original']['tokens']!=r['arms']['base']['tokens']]
    return dict(rows=len(rows),informative_rows=len(informative),base_zero_exact=sum(r['arms']['base']==r['arms']['zero'] for r in rows),
        original_distinct_free_rows=len(distinctive),
        free_same_original={k:sum(r['arms'][k]['tokens']==r['arms']['original']['tokens'] for r in rows) for k in CANDIDATES},
        distinctive_free_same_original={k:sum(r['arms'][k]['tokens']==r['arms']['original']['tokens'] for r in distinctive) for k in CANDIDATES},
        portable_better_than_direct=better('portable','direct'),portable_better_than_zero=better('portable','zero'),
        portable_better_than_historical_normalized=better('portable','normalized'),
        portable_relative_l2_at_most_half=len(informative)==len(rows) and all(r['residual_error']['portable']['relative_l2']<=.5 for r in informative),
        bounded_function_gate=len(informative)==len(rows) and better('portable','direct')==len(rows)
            and better('portable','zero')==len(rows) and all(r['residual_error']['portable']['relative_l2']<=.5 for r in informative))
def execute(prior,transport,recon,restored,qualification,arm,out,cold):
    import torch
    from safetensors.torch import save_file,load_file
    from vibeweights.native_cached_language import CachedNativeGenerator
    from probe_phi_bf16_native_transport import logit_dtype
    profile.verify_profile()
    torch.set_num_threads(2);torch.manual_seed(394)
    states,receipt=material(prior,recon,restored,qualification,arm)
    source=verify_transport(transport)
    require(read(prior/'report.json')['source']==source,'exact native Phi source binding')
    model,tok,info=load_candidate('phi',offline=True,expected=source)
    dtype=logit_dtype(model,tok);args=model_args(model,info,dtype)
    adapters={k:old.native_model(s) for k,s in states.items()}
    zero=old.abi.adapter();require(not bool(zero.output.weight.any()),'true zero residual')
    adapters={'zero':zero,**adapters};hashes={k:model_hash(v) for k,v in adapters.items()}
    gs={k:CachedNativeGenerator(model,adapter=adapters.get(k),execution='full-prefix',mode='midpoint',
        eos_ids=tuple(info['eos']),**args) for k in ARMS}
    rows=[];saved={}
    for i,prompt in enumerate(PROMPTS):
        ids=encode(tok,prompt);raw={};logits={}
        for name,g in gs.items():
            tokens,scores,count=diag.capture(g,ids,BUDGET)
            require(bool(torch.isfinite(scores).all()),'finite native logits')
            logits[name]=scores;key=f'{i:02d}-{name}'
            saved[key]=scores.detach().cpu().contiguous().clone()
            raw[name]=dict(tokens=list(tokens),text=tok.decode(tokens,skip_special_tokens=True),
                terminated=tokens[-1] in info['eos'],processed_tokens=count,
                first_logits_sha256=tensor_hash(scores),first_argmax=int(scores.argmax()),first_logits_key=key)
        require(torch.equal(logits['base'],logits['zero']) and
            {k:v for k,v in raw['base'].items() if k!='first_logits_key'}==
            {k:v for k,v in raw['zero'].items() if k!='first_logits_key'},'exact base/zero parity')
        # Omit distinct artifact keys from the per-arm records used for parity; deterministic key can be reconstructed.
        for a in raw.values():a.pop('first_logits_key')
        base=logits['base'].double();target=logits['original'].double()-base
        errors={k:old.error(target,logits[k].double()-base) for k in CANDIDATES}
        rows.append(dict(id=i,prompt=prompt,input_tokens=list(ids),arms=raw,residual_error=errors))
        print(arm,i,flush=True)
    file=out/'first-logits.safetensors'
    if not cold:save_file(saved,str(file))
    actual=load_file(str(file));require(set(actual)==set(saved) and all(torch.equal(actual[k],v) for k,v in saved.items()),'exact saved raw first logits')
    require(model_hash(model)==info['state_sha256'] and hashes=={k:model_hash(v) for k,v in adapters.items()},'frozen source/material')
    s=summarize(rows)
    return dict(contract=CONTRACT,status='COMPLETED',arm=arm,pins=PINS[arm],source=info,
        material=receipt,adapter_hashes=hashes,rows=rows,summary=s,
        first_logits_file_sha256=sha_file(file),first_logits_state_sha256=old.ref.state_digest(saved),
        source_and_adapters_unchanged=True,theta_executed=False,training_steps=0,
        original_rule_gate_pass=False,held_rule_inference=False,semantic_gain_pass=False,assimilation_pass=False,admission=False)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('prepare','run','cold'))
    for k in ('prior','transport','recon','restored','qualification','output'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--arm',required=True,choices=(ARM,))
    a=p.parse_args()
    if a.phase=='prepare':
        from huggingface_hub import snapshot_download
        s=verify_transport(a.transport)
        folder=Path(snapshot_download(repo_id=s['repo'],revision=s['revision'],allow_patterns=list(s['files'])))
        require(folder.name==s['revision'] and all(sha_file(folder/n)==h for n,h in s['files'].items()),'exact pinned source snapshot');return
    if a.phase=='run':a.output.mkdir(parents=True,exist_ok=False)
    r=execute(a.prior,a.transport,a.recon,a.restored,a.qualification,a.arm,a.output,a.phase=='cold')
    if a.phase=='run':dump(a.output/'report.json',r)
    else:
        exact=r==read(a.output/'report.json')
        dump(a.output/'cold.json',dict(cold_exact=exact,report_sha256=sha_file(a.output/'report.json'),training_steps=0,actual=r))
        require(exact,'exact cold portable native fidelity')

if __name__=='__main__':main()
