"""dev377: all four native Phi adapters, normalized vs direct vs exact output sidecar."""
import argparse
import os
from pathlib import Path
import probe_phi_hybrid_native_pilot as pilot
import probe_theta3b_phi_scale_normalization as norm
import probe_theta3b_phi_reconstruction as old
import probe_phi_rule_causal_diagnosis as diag
from probe_native_bootstrap_comparison import load_candidate,model_hash,require,sha_file,dump,read,tensor_hash
from probe_phi_local_fact_acquisition import verify_transport,encode,model_args

CONTRACT='dev377-phi-normalized-native-confirmation-v1'
PINS={
    "a": {
        "cold.json": "8d270623024505d417191ffc1460015527ddc5386afd0feb14fde29a728c7b96",
        "direct-latents.safetensors": "e48418b316bd3a43e1947f4490694283ed6457233929250f50b398bfae060701",
        "direct-reconstructed.safetensors": "f0ea29bba82574ec528fb47b1aed2d38a48f19ceab98c1355564f62612d6d794",
        "normalized-latents.safetensors": "f6e2270fe39acf840f1cc4b5b58d087b5d34e1f48db8ff9f641fc87257def204",
        "normalized-reconstructed.safetensors": "25ea0b0cb4030b342d2db49cb8487c35d82ca9484350291a4c7083e7c06fdc3d",
        "report.json": "edc943c7b349b87a444a28e5f7807d0046685e0d4c4b26c4c2b72edeb5370056",
        "scales.json": "86758bfeb08536668eff5c195ad8bf331c4a965ac42240f712e1b40f410e1325"
    },
    "a-control": {
        "cold.json": "3f0218ffe0a39e913c998cc9427a6e3ab41d7873ad90593db211c76ffcc1541e",
        "direct-latents.safetensors": "d08793d4c17a61ade035cd7a98c26cc32e60d7934dcebb7ad8440db55ebb3f30",
        "direct-reconstructed.safetensors": "bbd3c26399824e8529ec33fde6ed3b97b9cb48fa60d48e043013ea091dfffbac",
        "normalized-latents.safetensors": "aa0fec7cab479064869f635739943f209546671ec56a0ea218662682f5ac867d",
        "normalized-reconstructed.safetensors": "753a5e277dd79f937aa21a0f860d531aa8607e546ea31b1b1b873ff2a1950504",
        "report.json": "b91edbb701fd3532c2b8cbd64e9a8bcf0c5d1bea1961856b4b77a418e945c7d5",
        "scales.json": "140b1d2e8729b9752165a2537298bce436f666b87dc8fedbc088b173dc46e9ed"
    },
    "b": {
        "cold.json": "7ced6abea0649be9cea055f01fb3fda0bb9a5cf83077c7b8de98b16144775a1c",
        "direct-latents.safetensors": "d29962352df55f4e5f9509a2b6ae70c7c028213817e715fee7e2f8151f9a870f",
        "direct-reconstructed.safetensors": "15a64ec6a4fbcd2630afe60d89ebbdb813fb56accfa60fa3dac6b73bfc05be23",
        "normalized-latents.safetensors": "ff562275d8247deb1a696f1dd032df0c268b64ffdd7919b99b4595ded8447ed4",
        "normalized-reconstructed.safetensors": "f3869c98dd9fd64302b36dfb3db577801d6d8c11676178c6537ab5ae60df5d65",
        "report.json": "505e36d10c374f909af133111af164a05d24da0614f960fa8e3f9ba0ad5dcb97",
        "scales.json": "3a8c37e65119df0d63e139b3a031bad787bd2257d5f13b0d73507ca3e58dd3f0"
    },
    "b-control": {
        "cold.json": "9919f2e84763a8dec9a437b22dfafd2a134099881b2e6b8aafc907d100894d8f",
        "direct-latents.safetensors": "2ee9d2335e15bd54137f72cd2ce944172d6aac6a6fff393d31a1b097bd010a27",
        "direct-reconstructed.safetensors": "8515cafaee42b972506240bc4a0197393e481eccee21c9912f598ea201dc59f3",
        "normalized-latents.safetensors": "35d5781799d30d93cec0a64f152c4fce3a378e1bbc0759ce4f0cce987312f654",
        "normalized-reconstructed.safetensors": "f49bb4a53e45263458ed989567cd0c1273e39838acdcbc651fdcf45efc468baa",
        "report.json": "273f2fbcb5c8023289bc2597eab45ec686a2642892fa5fbe608ca2e380da18e2",
        "scales.json": "830f730712b40c78905fe15e6120913e13908deb92d299f1c3a550e8cab352cf"
    }
}
PROMPTS=(
 'Reply with the single word quartz.',
 'What is 23 minus 8? Answer with the numeral only.',
 'Name a mammal that lives in the ocean. Reply briefly.',
 'Is silver a metal or an animal? Answer with one word.',
 'Complete this sequence with one number: 3, 6, 9, 12,',
 'Which is smaller, 41 or 37? Reply only with the number.',
 'Give the opposite of the word shallow. Reply with one word.',
 'Name the color of fresh grass. Reply with one word.',
)
ARMS=('base','zero','original','direct','normalized','direct-hybrid','normalized-hybrid')
CANDIDATES=ARMS[3:]+('zero',)
BUDGET=16

def material(prior,recon,arm,out,cold):
    import torch
    from safetensors.torch import load_file,save_file
    pins=PINS[arm]
    require(set(p.name for p in recon.iterdir())==set(pins)
        and all(sha_file(recon/n)==h for n,h in pins.items()),'exact independently pinned final dev373 material')
    r,c=old.pinned_report(recon,pins)
    require(r['contract']==norm.CONTRACT and r['status']=='COMPLETED' and r['arm']==arm
        and r['source_and_theta_unchanged'] and not r['source_rule_gate_pass'] and not r['admission']
        and r['diagnostic_gates']['normalized_better_than_direct']
        and not r['diagnostic_gates']['normalized_relative_l2_at_most_half'],
        'preserve exact dev373 functional failure')
    state=old.abi.read_prior(prior)[arm+'.safetensors']
    require(old.ref.state_digest(state)==r['source_state_sha256'],'exact original material')
    states={'original':state}
    for k in ('direct','normalized'):
        fn=k+'-reconstructed.safetensors'
        require(r['material_sha256'][fn]==pins[fn],'report material pin')
        d=old.abi.canonical(load_file(str(recon/fn)))
        require(old.ref.state_digest(d)==r['result'][k]['reconstructed_state_sha256'],'state pin')
        states[k]=d
    side=out/'output-sidecar.safetensors'
    if not cold:save_file({pilot.OUTPUT:state[pilot.OUTPUT].contiguous().clone()},str(side))
    s=load_file(str(side));require(set(s)=={pilot.OUTPUT} and torch.equal(s[pilot.OUTPUT],state[pilot.OUTPUT]),'exact source output sidecar')
    files={'output-sidecar.safetensors':sha_file(side)}
    for k in ('direct','normalized'):
        h=pilot.hybrid(states[k],s);name=k+'-hybrid.safetensors';p=out/name
        if not cold:save_file({n:t.contiguous() for n,t in h.items()},str(p))
        require(old.ref.state_digest(load_file(str(p)))==old.ref.state_digest(h),'exact hybrid')
        files[name]=sha_file(p);states[k+'-hybrid']=h
    return states,dict(files=files,source_output_tensor_sha256=old.ref.vector_digest(s[pilot.OUTPUT]),
        source_output_values=s[pilot.OUTPUT].numel(),source_output_sidecar_bytes=side.stat().st_size,
        exact_source_tensor_carried=True)

def summarize(rows):
    informative=[r for r in rows if r['residual_error']['direct']['relative_l2'] is not None]
    def better(k,ref):
        return sum(r['residual_error'][k]['relative_l2']<r['residual_error'][ref]['relative_l2'] for r in informative)
    distinctive=[r for r in rows if r['arms']['original']['tokens']!=r['arms']['base']['tokens']]
    return dict(rows=len(rows),informative_rows=len(informative),base_zero_exact=sum(r['arms']['base']==r['arms']['zero'] for r in rows),
        original_distinct_free_rows=len(distinctive),
        free_same_original={k:sum(r['arms'][k]['tokens']==r['arms']['original']['tokens'] for r in rows) for k in CANDIDATES},
        distinctive_free_same_original={k:sum(r['arms'][k]['tokens']==r['arms']['original']['tokens'] for r in distinctive) for k in CANDIDATES},
        normalized_better_than_direct=better('normalized','direct'),
        normalized_better_than_zero=better('normalized','zero'),
        normalized_hybrid_better_than_normalized=better('normalized-hybrid','normalized'),
        normalized_hybrid_better_than_direct_hybrid=better('normalized-hybrid','direct-hybrid'),
        normalized_hybrid_better_than_zero=better('normalized-hybrid','zero'))

def execute(prior,transport,recon,arm,out,cold):
    import torch
    from safetensors.torch import save_file,load_file
    from vibeweights.native_cached_language import CachedNativeGenerator
    from probe_phi_bf16_native_transport import logit_dtype
    if cold:require(os.environ.get('HF_HUB_OFFLINE')=='1' and os.environ.get('TRANSFORMERS_OFFLINE')=='1','offline cold')
    torch.set_num_threads(2);torch.manual_seed(377)
    states,receipt=material(prior,recon,arm,out,cold)
    source=verify_transport(transport)
    require(read(prior/'report.json')['source']==source,'exact native Phi source binding')
    model,tok,info=load_candidate('phi',offline=cold,expected=source)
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
    p.add_argument('--phase',required=True,choices=('run','cold'))
    for k in ('prior','transport','recon','output'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--arm',required=True,choices=tuple(PINS))
    a=p.parse_args()
    if a.phase=='run':a.output.mkdir(parents=True,exist_ok=False)
    r=execute(a.prior,a.transport,a.recon,a.arm,a.output,a.phase=='cold')
    if a.phase=='run':dump(a.output/'report.json',r)
    else:
        exact=r==read(a.output/'report.json')
        dump(a.output/'cold.json',dict(cold_exact=exact,report_sha256=sha_file(a.output/'report.json'),training_steps=0,actual=r))
        require(exact,'exact cold all-arm native confirmation')

if __name__=='__main__':main()
