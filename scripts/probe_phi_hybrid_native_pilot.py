"""dev375: bounded native Phi behavior pilot using the first two completed dev370 arms."""
import argparse
import os
from pathlib import Path
import probe_theta3b_phi_reconstruction as old
import probe_phi_rule_causal_diagnosis as diag
import probe_phi_local_rule_acquisition as previous
from probe_native_bootstrap_comparison import load_candidate,model_hash,require,sha_file,dump,read,tensor_hash
from probe_phi_local_fact_acquisition import verify_transport,encode,model_args

CONTRACT='dev375-phi-hybrid-native-pilot-v1'
PINS={
 'a':{'report.json':'0c8b6a3c24b94bca0f5fd9dd49eff1dce0033c43563ba6b7b991fa82280f72b4',
      'cold.json':'283778c3192ec839e93cf79ca50b54fb6e49d83bf8aa3221c0b52012160e5869',
      'correct-latents.safetensors':'e48418b316bd3a43e1947f4490694283ed6457233929250f50b398bfae060701',
      'correct-reconstructed.safetensors':'f0ea29bba82574ec528fb47b1aed2d38a48f19ceab98c1355564f62612d6d794',
      'permuted-latents.safetensors':'e6fdd9a894b652c0ab69fba738cdc5745048237e541455de8b2121a07f85de7f',
      'permuted-reconstructed.safetensors':'988aa7e166baac0a4c3af9661d887f08e4c37d34aa8cbfa5add9e42cc99ce83a'},
 'a-control':{'report.json':'bced80800c80e3870d7948ed69b902018aa7a8af4686584f93faf1fdd706a767',
      'cold.json':'475a5b202261baf4cf19f158114fd930ef0574de6fdc5f63491fd31b3f8d07b7',
      'correct-latents.safetensors':'d08793d4c17a61ade035cd7a98c26cc32e60d7934dcebb7ad8440db55ebb3f30',
      'correct-reconstructed.safetensors':'bbd3c26399824e8529ec33fde6ed3b97b9cb48fa60d48e043013ea091dfffbac',
      'permuted-latents.safetensors':'7f4704decf4eeeb481007c7bc5ab810cb548ee89ea4bedaff46ec8dce641d58c',
      'permuted-reconstructed.safetensors':'2c312d9609b275bab4a269f12d530435b9d6ce5954ef29dd5554e26800455d67'}}
PROMPTS=(
 'Reply with the single word sapphire.',
 'What is 17 plus 6? Answer with the numeral only.',
 'Name a kind of bird that cannot fly. Reply briefly.',
 'Is copper a metal or a plant? Answer with one word.',
 'Complete this sequence with one number: 2, 4, 6, 8,',
 'Which is larger, 32 or 27? Reply only with the number.',
 'Give the opposite of the word narrow. Reply with one word.',
 'Name the color of a ripe lemon. Reply with one word.',
)
OUTPUT='output.weight'
BUDGET=16

def hybrid(decoded,sidecar):
    import torch
    old.abi.check_order(decoded);old.abi.canonical(decoded)
    require(set(sidecar)=={OUTPUT} and sidecar[OUTPUT].shape==decoded[OUTPUT].shape
        and sidecar[OUTPUT].dtype==torch.float32 and bool(torch.isfinite(sidecar[OUTPUT]).all()),'exact sidecar ABI')
    return old.abi.canonical({k:sidecar[k].clone() if k==OUTPUT else v.clone() for k,v in decoded.items()})

def materials(prior,recon,arm,out,cold):
    import torch
    from safetensors.torch import load_file,save_file
    pins=PINS[arm]
    require(set(p.name for p in recon.iterdir())==set(pins)
        and all(sha_file(recon/n)==h for n,h in pins.items()),'independently pinned complete dev370 artifact')
    r,c=old.pinned_report(recon,pins)
    require(r['contract']==old.CONTRACT and r['status']=='COMPLETED' and r['arm']==arm
        and r['source_and_theta_unchanged'] and not r['source_rule_gate_pass']
        and not r['diagnostic_gates']['correct_better_than_zero'] and not r['admission'],
        'technical material only, negative functional gate preserved')
    state=old.abi.read_prior(prior)[arm+'.safetensors']
    require(old.ref.state_digest(state)==r['source_state_sha256'],'exact original material')
    decoded={}
    for name in ('correct','permuted'):
        fn=name+'-reconstructed.safetensors'
        require(r['material_sha256'][fn]==pins[fn],'exact report file binding')
        d=old.abi.canonical(load_file(str(recon/fn)))
        require(old.ref.state_digest(d)==r['result'][name]['reconstructed_state_sha256'],'exact state binding')
        decoded[name]=d
    side=out/'output-sidecar.safetensors'
    if not cold:save_file({OUTPUT:state[OUTPUT].contiguous().clone()},str(side))
    s=load_file(str(side))
    require(torch.equal(s[OUTPUT],state[OUTPUT]),'exact source output sidecar')
    h=hybrid(decoded['correct'],s)
    hp=out/'hybrid.safetensors'
    if not cold:save_file({k:v.contiguous() for k,v in h.items()},str(hp))
    require(old.ref.state_digest(load_file(str(hp)))==old.ref.state_digest(h),'exact hybrid state')
    return {'original':state,**decoded,'hybrid':h},dict(sidecar_sha256=sha_file(side),
        hybrid_sha256=sha_file(hp),sidecar_tensor_sha256=old.ref.vector_digest(s[OUTPUT]),
        sidecar_values=s[OUTPUT].numel(),sidecar_bytes=side.stat().st_size,
        hybrid_bytes=hp.stat().st_size,exact_source_tensor_carried=True)

def execute(prior,transport,recon,arm,out,cold):
    import torch
    from vibeweights.native_cached_language import CachedNativeGenerator
    from probe_phi_bf16_native_transport import logit_dtype
    if cold:require(os.environ.get('HF_HUB_OFFLINE')=='1' and os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline cold')
    torch.set_num_threads(2);torch.manual_seed(375)
    states,receipt=materials(prior,recon,arm,out,cold)
    source=verify_transport(transport)
    require(read(prior/'report.json')['source']==source,'exact native Phi source binding')
    model,tok,info=load_candidate('phi',offline=cold,expected=source)
    dtype=logit_dtype(model,tok)
    args=model_args(model,info,dtype)
    adapters={k:old.native_model(s) for k,s in states.items()}
    zero=old.abi.adapter()
    require(not bool(zero.output.weight.any()),'true zero residual control')
    adapters={'zero':zero,**adapters}
    hashes={k:model_hash(v) for k,v in adapters.items()}
    gs={k:CachedNativeGenerator(model,adapter=v,execution='full-prefix',mode='midpoint',
        eos_ids=tuple(info['eos']),**args) for k,v in {'base':None,**adapters}.items()}
    rows=[]
    for i,prompt in enumerate(PROMPTS):
        ids=encode(tok,prompt);raw={};logits={}
        for name,g in gs.items():
            tokens,scores,count=diag.capture(g,ids,BUDGET)
            require(bool(torch.isfinite(scores).all()),'finite native logits')
            logits[name]=scores
            raw[name]=dict(tokens=list(tokens),text=tok.decode(tokens,skip_special_tokens=True),
                terminated=tokens[-1] in info['eos'],processed_tokens=count,
                first_logits_sha256=tensor_hash(scores),first_argmax=int(scores.argmax()))
        require(raw['base']==raw['zero'] and torch.equal(logits['base'],logits['zero']),'exact base/zero parity')
        # Compare actual adapter-induced logit changes, not mostly shared backbone logits.
        base=logits['base'].double();target=logits['original'].double()-base
        errors={k:old.error(target,logits[k].double()-base) for k in ('correct','permuted','hybrid','zero')}
        rows.append(dict(id=i,prompt=prompt,input_tokens=list(ids),arms=raw,residual_error=errors,
            same_original_free={k:raw[k]['tokens']==raw['original']['tokens'] for k in ('correct','permuted','hybrid','zero')}))
        print(arm,i,flush=True)
    require(model_hash(model)==info['state_sha256'] and hashes=={k:model_hash(v) for k,v in adapters.items()},
            'frozen Phi and all adapter states')
    informative=[r for r in rows if r['residual_error']['correct']['relative_l2'] is not None]
    summary=dict(rows=len(rows),informative_rows=len(informative),base_zero_exact=len(rows),
        free_same_original={k:sum(r['same_original_free'][k] for r in rows) for k in ('correct','permuted','hybrid','zero')},
        hybrid_better_than_correct=sum(r['residual_error']['hybrid']['relative_l2']<r['residual_error']['correct']['relative_l2'] for r in informative),
        hybrid_better_than_zero=sum(r['residual_error']['hybrid']['relative_l2']<1. for r in informative))
    return dict(contract=CONTRACT,status='COMPLETED',arm=arm,pins=PINS[arm],source=info,
        material=receipt,adapter_hashes=hashes,rows=rows,summary=summary,
        source_and_adapters_unchanged=True,theta_executed=False,training_steps=0,
        partial_two_arm_pilot=True,original_rule_gate_pass=False,held_rule_inference=False,
        semantic_gain_pass=False,assimilation_pass=False,admission=False)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',required=True,choices=('run','cold'))
    for k in ('prior','transport','recon','output'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--arm',required=True,choices=tuple(PINS))
    a=p.parse_args()
    if a.phase=='run':a.output.mkdir(parents=True,exist_ok=False)
    r=execute(a.prior,a.transport,a.recon,a.arm,a.output,a.phase=='cold')
    if a.phase=='run':dump(a.output/'report.json',r)
    else:
        exact=r==read(a.output/'report.json')
        dump(a.output/'cold.json',dict(cold_exact=exact,report_sha256=sha_file(a.output/'report.json'),
            training_steps=0,actual=r))
        require(exact,'exact cold native pilot')

if __name__=='__main__':main()
