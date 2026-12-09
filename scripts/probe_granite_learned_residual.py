"""ABA A2: train bounded adapters on actual frozen Granite hidden states.

Source: earlier native layer's residual. Target: later layer's residual.
The later layer is computationally executed but its output discarded during
interventions. This diagnostic is not an efficient layer replacement,
foreign-fragment import, semantic learning, or self-initiated construction.
"""
import argparse
import hashlib
import json
from pathlib import Path
import random
from contextlib import contextmanager
import torch
from torch.nn import functional as F
from safetensors.torch import save_file,load_file
from huggingface_hub import snapshot_download
from transformers import AutoModelForCausalLM,AutoTokenizer
from probe_granite_sparse_fragment import MODEL,REV,WEIGHTS
from probe_bootstrap_family_comparison import model_hash,tensor_hash
from probe_real_language_baselines import sha_file
from probe_cold_operation_qualification import dump
from vibeweights.latent_port import ResidualAdapter

TRAIN=(
 'Describe the difference between sleet and snow in simple terms.',
 'Explain why coastal temperatures change less rapidly than inland temperatures.',
 'Beschreibe, warum sich morgens Tau auf Gras bilden kann.',
 'Warum kann eine Wolkendecke die nächtliche Abkühlung verringern?',
 'Describe two advantages of traveling by train compared with driving.',
 'What would be a practical way to pack a suitcase for a rainy trip?',
 'Welche Vor- und Nachteile hat eine Reise mit dem Fahrrad?',
 'Warum sollte man auf einer längeren Wanderung Wasser mitnehmen?',
 'Explain what a pulley does in a simple mechanical system.',
 'Why is a fuse used in an electrical circuit?',
 'Erkläre die Funktion eines Zahnrads in einer Maschine.',
 'Warum wird Wärmeleitpaste zwischen bestimmten Bauteilen verwendet?',
 'Compare a paper notebook and a digital notebook.',
 'How do a rectangle and a square differ?',
 'Vergleiche eine öffentliche Bibliothek mit einer Buchhandlung.',
 'Was unterscheidet einen Kalender von einer Uhr?',
)
HELD=(
 'Write a short story about a child who returns a lost key.',
 'Erzähle kurz, wie zwei Nachbarn gemeinsam ein Problem lösen.',
 'A schedule originally said room F; a later correction says room H. What is the current room?',
 'Im Register wurde die frühere Nummer 31 ersatzlos gestrichen. Ist eine neue Nummer bekannt?',
 'Explain how you would verify whether two measuring instruments disagree.',
 'Beschreibe, wie man bei widersprüchlichen Angaben eine Behauptung überprüft.',
 'A fictional seed is purple and weighs three grams. Its origin is not stated. What is its origin?',
 'Ein fiktives Gerät ist quadratisch und schwarz. Was lässt sich über sein Baujahr sagen?',
)
COHORT=hashlib.sha256(json.dumps([TRAIN,HELD],ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
SEED=297
RANK=32
CAP=.5
EPOCHS=12
ARMS=('skip','random','identity','shuffled','self-only','learned')

def hidden(out):
    x=out[0] if isinstance(out,tuple) and out else out
    if not isinstance(x,torch.Tensor) or x.ndim!=3 or not torch.isfinite(x).all():
        raise RuntimeError('native decoder output contract')
    return x

def input_hidden(args,kwargs):
    x=args[0] if args else kwargs.get('hidden_states')
    if not isinstance(x,torch.Tensor) or x.ndim!=3 or not torch.isfinite(x).all():
        raise RuntimeError('native decoder input contract')
    return x

def replacement(out,x):
    if hidden(out).shape!=x.shape:raise RuntimeError('native replacement shape')
    return (x,*out[1:]) if isinstance(out,tuple) else x

@contextmanager
def two_hooks(model,source_i,target_i,source_hook,target_hook):
    handles=[]
    try:
        handles.append(model.model.layers[source_i].register_forward_hook(source_hook,with_kwargs=True))
        handles.append(model.model.layers[target_i].register_forward_hook(target_hook,with_kwargs=True))
        yield
    finally:
        for h in handles:h.remove()

def model_forward(model,tokenizer,text):
    x=tokenizer.apply_chat_template([{'role':'user','content':text}],tokenize=True,
        add_generation_prompt=True,return_dict=True,return_tensors='pt')
    if x['input_ids'].shape[0]!=1 or not 1<=x['input_ids'].shape[1]<=256 or not torch.all(x['attention_mask']==1):
        raise RuntimeError('prompt token contract')
    with torch.no_grad():out=model(**x,use_cache=False)
    logits=out.logits[0,-1].detach().cpu().contiguous().clone()
    if not torch.isfinite(logits).all():raise RuntimeError('nonfinite logits')
    return logits

def reference(model,tokenizer,text,si,ti):
    state={};calls=[0,0]
    def source(_m,args,kwargs,out):
        calls[0]+=1
        state['source']=(hidden(out)-input_hidden(args,kwargs)).detach().clone()
    def target(_m,args,kwargs,out):
        calls[1]+=1
        state['pre']=input_hidden(args,kwargs).detach().clone()
        state['delta']=(hidden(out)-state['pre']).detach().clone()
    with two_hooks(model,si,ti,source,target):
        logits=model_forward(model,tokenizer,text)
    if calls!=[1,1] or not state['source'].shape==state['pre'].shape==state['delta'].shape:
        raise RuntimeError('reference port calls or shapes')
    state['logits']=logits
    return state

def objective(pred,target):
    # Per-prompt, scale-normalized energy error.
    return (pred-target).square().mean()/target.square().mean().clamp_min(1e-12)

def bounded_identity(source,pre):
    n=source.norm(dim=-1,keepdim=True)
    return source*torch.minimum(torch.ones_like(n),CAP*pre.norm(dim=-1,keepdim=True)/n.clamp_min(1e-12))

def make_adapter(dim):
    return ResidualAdapter(dim,dim,RANK,max_fraction=CAP)

def train_adapter(adapter,cache,key):
    optimizer=torch.optim.AdamW(adapter.parameters(),lr=.002,weight_decay=.001)
    initial=model_hash(adapter)
    losses=[];steps=0
    for epoch in range(EPOCHS):
        order=list(range(len(cache)));random.Random(SEED+epoch).shuffle(order)
        for i in order:
            row=cache[i];optimizer.zero_grad(set_to_none=True)
            loss=objective(adapter.residual(row[key],row['pre']),row['delta'])
            if not torch.isfinite(loss):raise RuntimeError('training nonfinite')
            loss.backward()
            torch.nn.utils.clip_grad_norm_(adapter.parameters(),1.)
            optimizer.step();steps+=1
        with torch.no_grad():losses.append(sum(float(objective(adapter.residual(s[key],s['pre']),s['delta'])) for s in cache)/len(cache))
    return {'steps':steps,'epoch_losses':losses,'before':initial,'after':model_hash(adapter)}

def intervene(model,tokenizer,text,si,ti,mode,adapters):
    state={};calls=[0,0]
    def source(_m,args,kwargs,out):
        calls[0]+=1
        state['source']=(hidden(out)-input_hidden(args,kwargs)).detach()
    def target(_m,args,kwargs,out):
        calls[1]+=1
        pre=input_hidden(args,kwargs)
        src=state['source']
        if mode=='skip':delta=torch.zeros_like(pre)
        elif mode=='identity':delta=bounded_identity(src,pre)
        elif mode=='shuffled':delta=adapters['learned'].residual(src.roll(31,dims=-1),pre)
        elif mode=='self-only':delta=adapters[mode].residual(pre,pre)
        else:delta=adapters[mode].residual(src,pre)
        # Native later-layer output is intentionally NOT used as source of
        # information. The original layer still executes, then is discarded.
        state['delta']=delta.detach().clone()
        return replacement(out,pre+delta)
    with two_hooks(model,si,ti,source,target):
        logits=model_forward(model,tokenizer,text)
    if calls!=[1,1]:raise RuntimeError('intervention port count')
    return logits,state['delta']

def kl(ref,pred):
    a=F.log_softmax(ref.double(),dim=-1)
    b=F.log_softmax(pred.double(),dim=-1)
    return float((a.exp()*(a-b)).sum())

def evaluate(model,tokenizer,si,ti,adapters):
    rows=[]
    for i,text in enumerate(HELD):
        ref=reference(model,tokenizer,text,si,ti)
        row={'case':i,'reference_logit_sha256':tensor_hash(ref['logits']),
             'source_sha256':tensor_hash(ref['source']),'reference_delta_sha256':tensor_hash(ref['delta']),
             'tokens':ref['source'].shape[1],'arms':{}}
        order=list(ARMS);random.Random(SEED+100+i).shuffle(order)
        row['order']=order
        for arm in order:
            logits,delta=intervene(model,tokenizer,text,si,ti,arm,adapters)
            row['arms'][arm]={'normalized_residual_error':float(objective(delta,ref['delta'])),
                'logit_kl':kl(ref['logits'],logits),
                'top1_match':int(logits.argmax())==int(ref['logits'].argmax()),
                'logit_sha256':tensor_hash(logits),'delta_sha256':tensor_hash(delta)}
        rows.append(row)
    summary={k:{'residual_error':sum(r['arms'][k]['normalized_residual_error'] for r in rows)/len(rows),
                'mean_logit_kl':sum(r['arms'][k]['logit_kl'] for r in rows)/len(rows),
                'top1_matches':sum(r['arms'][k]['top1_match'] for r in rows)} for k in ARMS}
    return rows,summary

def load_source():
    path=Path(snapshot_download(MODEL,revision=REV,local_files_only=False,allow_patterns=[
        '*.json','*.safetensors','*.txt','*.model','*.jinja','README.md','LICENSE*']))
    if path.name!=REV or sha_file(path/'model.safetensors')!=WEIGHTS:raise RuntimeError('source pin mismatch')
    tok=AutoTokenizer.from_pretrained(path,local_files_only=True,trust_remote_code=False)
    m=AutoModelForCausalLM.from_pretrained(path,local_files_only=True,trust_remote_code=False,
        use_safetensors=True,dtype=torch.float32,attn_implementation='eager').eval().requires_grad_(False)
    return m,tok,path

def load_source_offline():
    path=Path(snapshot_download(MODEL,revision=REV,local_files_only=True,allow_patterns=[
        '*.json','*.safetensors','*.txt','*.model','*.jinja','README.md','LICENSE*']))
    if path.name!=REV or sha_file(path/'model.safetensors')!=WEIGHTS:raise RuntimeError('cold core pin mismatch')
    tok=AutoTokenizer.from_pretrained(path,local_files_only=True,trust_remote_code=False)
    m=AutoModelForCausalLM.from_pretrained(path,local_files_only=True,trust_remote_code=False,
        use_safetensors=True,dtype=torch.float32,attn_implementation='eager').eval().requires_grad_(False)
    return m,tok,path

def run(folder):
    folder.mkdir(parents=True,exist_ok=False)
    report={'contract':'dev297-native-residual-alignment-v1','cohort':COHORT,'revision':REV,
        'model':MODEL,'precision':'FP32','rank':RANK,'cap':CAP,'epochs':EPOCHS,
        'source_updates':0,'semantic_gain_pass':False,'autonomous_adapter_creation_pass':False,
        'foreign_assimilation_pass':False,'promotion':False}
    try:
        model,tok,path=load_source()
        start=model_hash(model);ti=model.config.num_hidden_layers//2-1;si=ti-2;dim=model.config.hidden_size
        report.update(source_state_before=start,source_layer=si,target_layer=ti,hidden_size=dim,
            source_files={str(f.relative_to(path)):sha_file(f) for f in sorted(path.rglob('*')) if f.is_file()})
        cache=[reference(model,tok,t,si,ti) for t in TRAIN]
        report['training_activations']=[{'source':tensor_hash(s['source']),'target':tensor_hash(s['delta']),
            'pre':tensor_hash(s['pre']),'tokens':s['source'].shape[1]} for s in cache]
        # Match initialization and optimizer budgets for source-based/self-only.
        torch.manual_seed(SEED)
        adapters={'learned':make_adapter(dim)}
        torch.manual_seed(SEED)
        adapters['self-only']=make_adapter(dim)
        torch.manual_seed(SEED)
        adapters['random']=make_adapter(dim)
        with torch.no_grad():adapters['random'].up.weight.normal_(0,.02)
        report['training']={'learned':train_adapter(adapters['learned'],cache,'source'),
                            'self-only':train_adapter(adapters['self-only'],cache,'pre')}
        del cache
        report['adapter_files']={}
        for name,a in adapters.items():
            a.eval().requires_grad_(False)
            p=folder/(name+'.safetensors');save_file(a.state_dict(),p)
            report['adapter_files'][name]={'sha256':sha_file(p),'state':model_hash(a)}
        rows,summary=evaluate(model,tok,si,ti,adapters)
        after=model_hash(model)
        unchanged=after==start and all(model_hash(a)==report['adapter_files'][k]['state'] for k,a in adapters.items())
        structural=unchanged and summary['learned']['residual_error']<.9*summary['skip']['residual_error']
        behavior=structural and all(summary['learned']['mean_logit_kl']<summary[k]['mean_logit_kl'] for k in ('skip','random','identity','shuffled'))
        source_specific=behavior and summary['learned']['mean_logit_kl']<summary['self-only']['mean_logit_kl']
        report.update(status='COMPLETED',source_state_after=after,source_unchanged=after==start,
            adapters_unchanged=unchanged,rows=rows,summary=summary,structural_gate=structural,
            bounded_behavior_gate=behavior,source_specific_gate=source_specific,
            training_reference_forwards=len(TRAIN),held_reference_forwards=len(HELD),
            held_intervention_forwards=len(HELD)*len(ARMS))
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(folder/'report.json',report)

def cold(folder):
    report=json.loads((folder/'report.json').read_text(encoding='utf-8'))
    if report['status']!='COMPLETED' or report['cohort']!=COHORT:raise RuntimeError('prior report binding')
    model,tok,_=load_source_offline()
    if model_hash(model)!=report['source_state_before']:raise RuntimeError('cold core state')
    adapters={}
    for name,pin in report['adapter_files'].items():
        p=folder/(name+'.safetensors')
        if sha_file(p)!=pin['sha256']:raise RuntimeError('adapter file pin')
        a=make_adapter(report['hidden_size'])
        a.load_state_dict(load_file(p),strict=True);a.eval().requires_grad_(False)
        if model_hash(a)!=pin['state']:raise RuntimeError('adapter state pin')
        adapters[name]=a
    rows,summary=evaluate(model,tok,report['source_layer'],report['target_layer'],adapters)
    exact=rows==report['rows'] and summary==report['summary'] and model_hash(model)==report['source_state_before']
    dump(folder/'cold.json',{'contract':report['contract'],'cold_exact':exact,'source_cached_local':True,
        'training_steps':0,'held_forward_calls':len(HELD)*(1+len(ARMS)),'rows':rows,'summary':summary})
    if not exact:raise RuntimeError('cold parity mismatch')

def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('train','cold'),required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(SEED)
    (run if a.phase=='train' else cold)(a.output)

if __name__=='__main__':main()
