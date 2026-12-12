"""Dev336: explicit Phi full-prefix native transport; no automatic cache fallback."""
import argparse,hashlib,json
from pathlib import Path
import torch
from safetensors.torch import save_file,load_file
from probe_native_bootstrap_comparison import load_candidate,model_hash,tensor_hash,sha_file,dump,read,require
from probe_phi_bf16_native_transport import full,encode,logit_dtype,BUDGET,CAP,WIDTH,REQUEST,GOAL
from vibeweights.native_cached_language import CachedNativeGenerator
from vibeweights.causal_instruction import CausalInstructionAdapter
from vibeweights.native_language import NativeLanguageExpert
from vibeweights.environment import Environment,Signal,Limits

PROMPTS=('Return only the word cedar.',
         'Name one instrument used to measure temperature.',
         'Give two common objects found in a kitchen.',
         'Gib nur das Wort Wolke aus.',
         'Nenne ein Gerät zur Messung der Entfernung.',
         'Nenne zwei typische Tätigkeiten in einer Gärtnerei.')
MODES=('base','zero','perturbed');SEED=336
PRIOR={'run':48350359322,'artifact':16308432867,
       'report_sha256':'48ee66dd8cf6891d1a8a07489802ba67198bd7b5d6926e947370d4cbe5a0e771'}
COHORT=hashlib.sha256(json.dumps([PROMPTS,MODES,SEED,BUDGET,CAP,WIDTH,PRIOR],
    ensure_ascii=False,separators=(',',':')).encode()).hexdigest()


def dependency(prior):
    require(sha_file(prior/'report.json')==PRIOR['report_sha256'],'dev334 original report pin')
    r=read(prior/'report.json')
    require(r['status']=='COMPLETED' and r['source_and_material_unchanged']
        and not r['technical_transport_gate'] and r['training_steps']==0
        and not r['admission'],'dev334 preliminary failure dependency')
    return r['source']


def adapters_for(dim):
    torch.manual_seed(SEED)
    z=CausalInstructionAdapter(dim,width=WIDTH,max_fraction=CAP)
    p=CausalInstructionAdapter(dim,width=WIDTH,max_fraction=CAP)
    p.load_state_dict(z.state_dict(),strict=True)
    with torch.no_grad():p.output.weight.normal_(std=.005)
    return {'zero':z.eval().requires_grad_(False),'perturbed':p.eval().requires_grad_(False)}


def make(model,info,a,dtype,execution):
    layers=model.model.layers
    return CachedNativeGenerator(model,source_layer=len(layers)//2-1,target_layer=len(layers)-6,
        vocab_size=model.config.vocab_size,eos_ids=tuple(info['eos']),adapter=a,
        native_dtype=torch.bfloat16,logits_dtype=dtype,execution=execution)


def assess(model,tok,info,adapters):
    dtype=logit_dtype(model,tok);rows=[]
    for i,prompt in enumerate(PROMPTS):
        ids=encode(tok,prompt);arms={}
        for mode in MODES:
            a=adapters.get(mode)
            reference,ref,changes=full(model,ids,a,info['eos'])
            g=make(model,info,a,dtype,'full-prefix');actual=[]
            tail,n=g.generate(ids,BUDGET,observe=actual.append)
            ref_hashes=[tensor_hash(x) for x in ref]
            actual_hashes=[tensor_hash(x) for x in actual]
            count_exact=n==sum(len(ids)+j for j in range(len(tail)))
            e=NativeLanguageExpert('phi-'+mode,g,vocab_size=model.config.vocab_size,
                input_limit=256-BUDGET,output_limit=BUDGET)
            def verifier(snapshot,values):
                return [s.values for s in snapshot if (s.scope,s.topic)==REQUEST]==[ids] and values==reference
            result=Environment([e],{GOAL:verifier}).run((Signal(*REQUEST,ids),),GOAL,
                limits=Limits(steps=2,rounds=2,signals=8))
            proposals=[tuple(h['values']) for h in result['hypotheses'] if (h['scope'],h['topic'])==GOAL]
            transported=result['status']=='OK' and tuple(result['value'])==reference and proposals==[tail] and not result['faults']
            require(not any(l._forward_hooks for l in model.model.layers),'hook cleanup')
            arms[mode]=dict(reference_tokens=list(reference),actual_tokens=list(tail),
                reference_hashes=ref_hashes,actual_hashes=actual_hashes,
                processed_tokens=n,count_exact=count_exact,realized_residual_norms=changes,
                transported=transported,environment_status=result['status'],
                parity=reference==tail and ref_hashes==actual_hashes and count_exact and transported)
        b,z,p=(arms[m] for m in MODES)
        zero_exact=b['reference_hashes']==z['reference_hashes'] and b['actual_hashes']==z['actual_hashes'] and b['actual_tokens']==z['actual_tokens'] and not any(z['realized_residual_norms'])
        changed=any(p['realized_residual_norms']) and p['reference_hashes'][0]!=b['reference_hashes'][0]
        # Cache remains an explicit separate diagnostic, not a fallback or gate.
        cg=make(model,info,None,dtype,'cached');cached=[]
        ct,cn=cg.generate(ids,BUDGET,observe=cached.append)
        require(cn==len(ids)+len(ct)-1,'cache processed token count')
        rows.append(dict(case=i,prompt=prompt,input_tokens=len(ids),arms=arms,
            zero_exact=zero_exact,intervention=changed,
            cached_diagnostic=dict(tokens=list(ct),hashes=[tensor_hash(x) for x in cached],
                processed_tokens=cn,token_match=list(ct)==b['reference_tokens'],
                logit_match=[tensor_hash(x) for x in cached]==b['reference_hashes'])))
        print('dev336 case',i,flush=True)
    ids=encode(tok,PROMPTS[0])
    e=NativeLanguageExpert('phi-deny',make(model,info,adapters['perturbed'],dtype,'full-prefix'),
        vocab_size=model.config.vocab_size,input_limit=256-BUDGET,output_limit=BUDGET)
    denied=Environment([e],{GOAL:lambda _snapshot,_values:False}).run((Signal(*REQUEST,ids),),
        GOAL,limits=Limits(steps=2,rounds=2,signals=8))
    return dict(rows=rows,deny_ok=denied['status']=='STAGNATION' and denied['value'] is None and not denied['faults'])


def gate(result):
    return result['deny_ok'] and len(result['rows'])==len(PROMPTS) and all(
        r['zero_exact'] and r['intervention'] and all(a['parity'] for a in r['arms'].values())
        for r in result['rows'])


def run(folder,prior):
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev336-explicit-phi-full-prefix-v1',cohort=COHORT,dependency=PRIOR,
        training_steps=0,admission=False,semantic_gain_pass=False,assimilation_pass=False)
    try:
        source=dependency(prior)
        model,tok,info=load_candidate('phi');require(info==source,'dev334 exact source identity')
        report['source']=info;adapters=adapters_for(info['hidden_size'])
        material={}
        for name,a in adapters.items():
            f=folder/(name+'.safetensors');save_file(a.state_dict(),f)
            material[name]=dict(file_sha256=sha_file(f),state_sha256=model_hash(a))
        report['material']=material;result=assess(model,tok,info,adapters)
        unchanged=model_hash(model)==info['state_sha256'] and all(model_hash(a)==material[k]['state_sha256'] for k,a in adapters.items())
        require(unchanged,'material changed')
        report.update(status='COMPLETED',result=result,source_and_material_unchanged=unchanged,
            technical_full_prefix_gate=gate(result),cache_equivalence_claim=False)
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(folder/'report.json',report)


def cold(folder,prior):
    source=dependency(prior);r=read(folder/'report.json')
    require(r['status']=='COMPLETED' and r['cohort']==COHORT and r['source']==source,'cold report')
    model,tok,info=load_candidate('phi',offline=True,expected=source)
    adapters=adapters_for(info['hidden_size'])
    for k,a in adapters.items():
        f=folder/(k+'.safetensors');require(sha_file(f)==r['material'][k]['file_sha256'],'cold material bytes')
        a.load_state_dict(load_file(f),strict=True)
        require(model_hash(a)==r['material'][k]['state_sha256'],'cold material state')
    result=assess(model,tok,info,adapters)
    exact=result==r['result'] and model_hash(model)==info['state_sha256'] and all(model_hash(a)==r['material'][k]['state_sha256'] for k,a in adapters.items())
    dump(folder/'cold.json',dict(cold_exact=exact,result=result,training_steps=0))
    require(exact,'cold mismatch')


def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('run','cold'),required=True)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--prior',type=Path,required=True);a=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(SEED)
    if a.phase=='run':run(a.output,a.prior)
    else:cold(a.output,a.prior)

if __name__=='__main__':main()
