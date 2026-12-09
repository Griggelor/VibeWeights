"""Dev334: actual Phi BF16 transport, existing cached generator and Environment.
Random bounded FP32 side material is a technical intervention, not competence.
"""
import argparse,json,hashlib
from pathlib import Path
import torch
from safetensors.torch import save_file,load_file
from probe_native_bootstrap_comparison import load_candidate,model_hash,tensor_hash,sha_file,dump,read,require
from vibeweights.native_cached_language import CachedNativeGenerator
from vibeweights.causal_instruction import CausalInstructionAdapter
from vibeweights.native_language import NativeLanguageExpert
from vibeweights.environment import Environment,Signal,Limits

PROMPTS=('Return only the word amber.',
         'Name one object used to measure time.',
         'Gib nur das Wort Birke aus.',
         'Nenne zwei typische Tätigkeiten in einer Werkstatt.')
MODES=('base','zero','perturbed')
SEED=334; BUDGET=8; WIDTH=32; CAP=.25
MAX_ERROR=.5; MAX_KL=.002
COHORT=hashlib.sha256(json.dumps([PROMPTS,MODES,SEED,BUDGET,WIDTH,CAP,MAX_ERROR,MAX_KL],
    ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
REQUEST=('global','language:tokens');GOAL=('global','language:proposal')

def hidden(out):
    x=out[0] if isinstance(out,tuple) else out
    require(isinstance(x,torch.Tensor) and x.ndim==3 and x.dtype==torch.bfloat16,'native hidden contract')
    return x

def encode(tok,prompt):
    x=tok.apply_chat_template([dict(role='user',content=prompt)],tokenize=True,
        add_generation_prompt=True,return_dict=True,return_tensors='pt')
    ids=x['input_ids'][0].tolist()
    require(x['input_ids'].shape[0]==1 and torch.all(x['attention_mask']==1) and 1<=len(ids)<=256-BUDGET,'token budget')
    return tuple(ids)

@torch.inference_mode()
def full(model,ids,adapter,ends):
    layers=model.model.layers;src=len(layers)//2-1;dst=len(layers)-6
    handles=[];state={};tail=[];logits=[];changes=[];calls=[0,0]
    def get(_m,_args,out):
        calls[0]+=1;state['source']=hidden(out).detach().float()
    def put(_m,_args,out):
        calls[1]+=1;h=hidden(out);delta=adapter(state['source'],h.float())
        # Independent whole-prefix adapter, not the cached session.
        y=torch.where(delta==0,h,(h.float()+delta).to(h.dtype))
        change=(y.double()-h.double()).norm(dim=-1)
        require(torch.isfinite(y).all() and (change<=h.double().norm(dim=-1)*CAP+1e-12).all(),'full residual bound')
        changes.append(float(change.max()))
        return (y,*out[1:]) if isinstance(out,tuple) else y
    try:
        if adapter is not None:
            handles.append(layers[src].register_forward_hook(get))
            handles.append(layers[dst].register_forward_hook(put))
        for _ in range(BUDGET):
            x=torch.tensor([list(ids)+tail],dtype=torch.long)
            out=model(input_ids=x,attention_mask=torch.ones_like(x),use_cache=False)
            require(torch.isfinite(out.logits[0,-1]).all(),'full logits')
            s=out.logits[0,-1].float()
            logits.append(s.detach().clone())
            t=int(s.argmax());tail.append(t)
            if t in ends:break
        require(adapter is None or calls==[len(tail)]*2,'full adapter call count')
        return tuple(tail),logits,changes
    finally:
        for h in handles:h.remove()

def make(model,info,adapter,logits_dtype):
    layers=model.model.layers
    return CachedNativeGenerator(model,source_layer=len(layers)//2-1,target_layer=len(layers)-6,
        vocab_size=model.config.vocab_size,eos_ids=tuple(info['eos']),adapter=adapter,
        native_dtype=torch.bfloat16,logits_dtype=logits_dtype)

@torch.inference_mode()
def logit_dtype(model,tok):
    x=torch.tensor([list(encode(tok,PROMPTS[0]))],dtype=torch.long)
    dtype=model(input_ids=x,attention_mask=torch.ones_like(x),use_cache=False).logits.dtype
    require(dtype in (torch.float32,torch.bfloat16),'observed native logit dtype')
    return dtype

def assess(model,tok,info,adapters):
    dtype=logit_dtype(model,tok);rows=[]
    for i,prompt in enumerate(PROMPTS):
        ids=encode(tok,prompt);arm={}
        for mode in MODES:
            a=adapters.get(mode)
            reference,ref,changes=full(model,ids,a,info['eos'])
            g=make(model,info,a,dtype);cached=[]
            tail,n=g.generate(ids,BUDGET,observe=cached.append)
            require(n==len(ids)+len(tail)-1,'cached processed token count')
            expert=NativeLanguageExpert('phi-'+mode,g,vocab_size=model.config.vocab_size,input_limit=248,output_limit=BUDGET)
            def verifier(snapshot,values):
                return [s.values for s in snapshot if (s.scope,s.topic)==REQUEST]==[ids] and values==reference
            e=Environment([expert],{GOAL:verifier})
            result=e.run((Signal(*REQUEST,ids),),GOAL,limits=Limits(steps=2,rounds=2,signals=8))
            proposals=[tuple(h['values']) for h in result['hypotheses'] if (h['scope'],h['topic'])==GOAL]
            transported=result['status']=='OK' and tuple(result['value'])==reference and proposals==[tail] and not result['faults']
            require(not any(l._forward_hooks for l in model.model.layers),'hook cleanup')
            err=[];kl=[]
            for x,y in zip(ref,cached):
                err.append(float((x-y).abs().max()))
                lp=x.log_softmax(-1);lq=y.log_softmax(-1)
                kl.append(float((lp.exp()*(lp-lq)).sum().clamp_min(0)))
            passed=reference==tail and len(ref)==len(cached) and max(err)<=MAX_ERROR and max(kl)<=MAX_KL and transported
            arm[mode]=dict(full_tokens=list(reference),cached_tokens=list(tail),
                full_hashes=[tensor_hash(x) for x in ref],cached_hashes=[tensor_hash(x) for x in cached],
                max_abs_errors=err,kl=kl,realized_residual_norms=changes,transported=transported,
                cached_processed_tokens=n,environment_status=result['status'],parity=passed)
        b,z,p=(arm[m] for m in MODES)
        zero_exact=b['full_hashes']==z['full_hashes'] and b['cached_hashes']==z['cached_hashes'] and b['full_tokens']==z['full_tokens'] and b['cached_tokens']==z['cached_tokens'] and not any(z['realized_residual_norms'])
        intervention=any(p['realized_residual_norms']) and p['full_hashes'][0]!=b['full_hashes'][0]
        rows.append(dict(case=i,prompt=prompt,arms=arm,zero_exact=zero_exact,intervention=intervention))
        print('dev334 case',i,flush=True)
    ids=encode(tok,PROMPTS[0]);g=make(model,info,adapters['perturbed'],dtype)
    e=NativeLanguageExpert('phi-deny',g,vocab_size=model.config.vocab_size,input_limit=248,output_limit=BUDGET)
    denied=Environment([e],{GOAL:lambda _snapshot,_values:False}).run((Signal(*REQUEST,ids),),GOAL,limits=Limits(steps=2,rounds=2,signals=8))
    deny_ok=denied['status']=='STAGNATION' and denied['value'] is None and not denied['faults']
    return dict(rows=rows,logits_dtype=str(dtype),deny_ok=deny_ok)

def create_adapters(dim):
    torch.manual_seed(SEED)
    z=CausalInstructionAdapter(dim,width=WIDTH,max_fraction=CAP)
    p=CausalInstructionAdapter(dim,width=WIDTH,max_fraction=CAP)
    p.load_state_dict(z.state_dict(),strict=True)
    with torch.no_grad():p.output.weight.normal_(std=.005)
    return {'zero':z.eval().requires_grad_(False),'perturbed':p.eval().requires_grad_(False)}

def gate(result):
    return result['deny_ok'] and all(row['zero_exact'] and row['intervention'] and
        all(a['parity'] for a in row['arms'].values()) for row in result['rows'])

def run(folder):
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev334-native-phi-bf16-transport-v1',cohort=COHORT,training_steps=0,
        admission=False,semantic_gain_pass=False,assimilation_pass=False,autonomous_growth_pass=False)
    try:
        model,tok,info=load_candidate('phi');report['source']=info
        adapters=create_adapters(info['hidden_size'])
        material={}
        for name,a in adapters.items():
            f=folder/(name+'.safetensors');save_file(a.state_dict(),f)
            material[name]=dict(file_sha256=sha_file(f),state_sha256=model_hash(a))
        report['material']=material
        result=assess(model,tok,info,adapters)
        unchanged=model_hash(model)==info['state_sha256'] and all(model_hash(a)==material[k]['state_sha256'] for k,a in adapters.items())
        require(unchanged,'material changed')
        report.update(status='COMPLETED',result=result,source_and_material_unchanged=unchanged,technical_transport_gate=gate(result))
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(folder/'report.json',report)

def cold(folder):
    r=read(folder/'report.json')
    require(r['status']=='COMPLETED' and r['cohort']==COHORT,'cold report')
    model,tok,info=load_candidate('phi',offline=True,expected=r['source'])
    adapters=create_adapters(info['hidden_size'])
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
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(SEED)
    if a.phase=='run':run(a.output)
    else:cold(a.output)

if __name__=='__main__':main()
