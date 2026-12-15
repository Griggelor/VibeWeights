"""Native sequence reception comparison with frozen Granite and separate explicit-rule controls."""
import argparse,json,random,re
from pathlib import Path
import torch
from torch.nn import functional as F
from safetensors.torch import save_file,load_file
from vibeweights.adaptive_latent import AdaptiveLatentExpert,collect_latent
from vibeweights.latent_sequence_port import SequenceReader,collect_sequence
from vibeweights.dialogue_learning import pin,require
from probe_granite_learned_residual import hidden
from probe_granite_adaptive_latent import head,check_head,WIDTH,CAP,RULES
from probe_native_latent_depth import (SOURCE,sha,load_source,load_source_offline,
    model_hash,target_ids,tensor_hash,dump,score)
from cohort_native_sequence import cohort,summarize,MODES,ARMS,RANK,STEPS

CONTRACT='dev581-native-sequence-reception-v1'
SEED=581

def setup():
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(SEED)

def encoded(tok,prompt):
    x=tok.apply_chat_template([{'role':'user','content':prompt}],tokenize=True,
        add_generation_prompt=True,return_dict=True,return_tensors='pt')
    require(x['input_ids'].shape[0]==1 and 1<=x['input_ids'].shape[1]<=256 and bool(torch.all(x['attention_mask']==1)),
        'bounded native prompt')
    return x

@torch.no_grad()
def capture(model,tok,prompt):
    states={};calls=[0,0];layers=model.model.layers
    def read(_m,_a,out):
        calls[0]+=1;states['sequence']=hidden(out).detach().clone()
    def write(_m,_a,out):
        calls[1]+=1;states['target']=hidden(out)[:,-1,:].detach().clone()
    hs=[layers[len(layers)//2-1].register_forward_hook(read),layers[-1].register_forward_hook(write)]
    try:
        x=encoded(tok,prompt);out=model(**x,use_cache=False)
        states['logits']=out.logits[0,-1].detach().clone()
    finally:
        for h in hs:h.remove()
    require(calls==[1,1] and states['sequence'].shape[:2]==x['input_ids'].shape and states['sequence'].shape[-1]==1024,
        'actual native sequence hooks')
    states['parity_error']=check_head(model,states)
    return states

def make(owner,mode):
    e=AdaptiveLatentExpert(owner,1024,width=WIDTH,iterations=2,max_fraction=CAP)
    r=SequenceReader(owner,1024,rank=RANK) if mode=='attention' else None
    return e,r

def view(mode,r,rows):
    values=[]
    for q in rows:
        s=q['sequence'];t=q['target']
        if mode=='attention':v,_=r(s,t)
        elif mode=='mean':v=s.mean(1)
        else:v=s[:,-1,:]
        values.append(v)
    return torch.cat(values)

def fit(model,e,r,mode,cache,owner,labels):
    params=list(e.parameters())+(list(r.parameters()) if r else [])
    opt=torch.optim.AdamW(params,lr=.002,weight_decay=.001)
    rng=random.Random(SEED);before=model_hash(e);reader_before=model_hash(r) if r else None
    losses=[];pair_ids=sorted({q['pair'] for q in cache if q['pair'] is not None})
    neutral=[q for q in cache if q['rule'] is None]
    for step in range(STEPS):
        ids=rng.sample(pair_ids,2)
        p=[q for q in cache if q['pair'] in ids and q['rule']==owner]
        n=[q for q in cache if q['pair'] in ids and q['rule'] not in (owner,None)]
        n+=rng.sample(neutral,2)
        require(len(p)==4 and len(n)==6 and {q['label'] for q in p}=={'A','B'},'balanced local practice')
        batch=p+n;src=view(mode,r,batch);tgt=torch.cat([q['target'] for q in batch])
        ys=torch.tensor([labels[q['label']] for q in p]);g=torch.tensor([1.]*4+[0.]*6)
        opt.zero_grad(set_to_none=True)
        loss=F.binary_cross_entropy_with_logits(e.relevance_logits(src,tgt,source_grad=r is not None),g)
        loss+=F.cross_entropy(head(model,tgt[:4]+e.residual(src[:4],tgt[:4],source_grad=r is not None)),ys)
        require(bool(torch.isfinite(loss)),'finite source-view fit')
        loss.backward();torch.nn.utils.clip_grad_norm_(params,1.);opt.step()
        if step%12==0 or step==STEPS-1:losses.append(float(loss.detach()))
    e.eval().requires_grad_(False)
    if r:r.eval().requires_grad_(False)
    return dict(steps=STEPS,before=before,after=model_hash(e),reader_before=reader_before,
        reader_after=model_hash(r) if r else None,loss_samples=losses)

def readout(model,tok,q,wanted):
    return score(model,tok,q,wanted)

@torch.no_grad()
def evaluate(model,tok,rows,pop,labels):
    cache=[{**q,**capture(model,tok,q['prompt'])} for q in rows]
    by={(q['pair'],q['swap'],q['rule']):q for q in cache if q['rule']}
    out=[]
    for q in cache:
        tgt=q['target'];seq=q['sequence'];wanted=labels[q['label']] if q['label'] else int(q['logits'].argmax())
        arms={'baseline':dict(readout=readout(model,tok,tgt,wanted),active=[],work=0,receipt=None)}
        for arm in ARMS[1:]:
            mode='attention' if arm=='attention-counter-source' else arm
            es,rs=pop[mode];xs=list(es.values())
            use=by[(q['pair'],not q['swap'],q['rule'])]['sequence'] if arm=='attention-counter-source' and q['rule'] else seq
            if mode=='attention':d,rec=collect_sequence(xs,rs,use,tgt,max_fraction=CAP)
            else:d,rec=collect_latent(xs,use.mean(1) if mode=='mean' else use[:,-1,:],tgt,max_fraction=CAP)
            arms[arm]=dict(readout=readout(model,tok,tgt+d,wanted),active=rec['active'],
                work=sum(es[k].iterations for k in rec['active']),receipt=rec)
        # Separate known-rule prompt, never used in the learned arms or fit.
        explicit=None
        if q['explicit']:
            v=capture(model,tok,q['explicit']);l=v['logits'];choice=max(labels,key=lambda k:float(l[labels[k]]))
            explicit=dict(first_token=readout(model,tok,v['target'],wanted),choice=choice,choice_correct=choice==q['label'],
                prompt_sha256=pin(q['explicit']),source_sha256=tensor_hash(v['sequence']))
        out.append(dict(id=q['id'],wanted_token=wanted,sequence_sha256=tensor_hash(seq),
            target_sha256=tensor_hash(tgt),parity_error=q['parity_error'],arms=arms,explicit=explicit))
    return out

def explicit_totals(rows):
    v=[x['explicit'] for x in rows if x['explicit']]
    return dict(cases=len(v),first_token_correct=sum(x['first_token']['verified'] for x in v),
        two_choice_correct=sum(x['choice_correct'] for x in v))

def save_material(output,r,pop):
    for mode,(es,rs) in pop.items():
        for k,e in es.items():
            items=[('core',e)]+([('reader',rs[k])] if mode=='attention' else [])
            for kind,m in items:
                name=mode+'-'+k+'-'+kind;p=output/(name+'.safetensors');save_file(m.state_dict(),p)
                r['files'][name]=dict(file=sha(p.read_bytes()),state=model_hash(m))

def restore(output,r):
    pop={}
    for mode in MODES:
        es={};rs={}
        for owner in RULES:
            e,reader=make(owner,mode)
            for kind,m in [('core',e)]+([('reader',reader)] if reader else []):
                name=mode+'-'+owner+'-'+kind;p=output/(name+'.safetensors');v=r['files'][name]
                require(sha(p.read_bytes())==v['file'],'exact source-view file')
                m.load_state_dict(load_file(p),strict=True);m.eval().requires_grad_(False)
                require(model_hash(m)==v['state'],'exact source-view material')
            es[owner]=e
            if reader:rs[owner]=reader
        pop[mode]=(es,rs)
    return pop

def pins(pop):
    return {mode:{'cores':{k:model_hash(v) for k,v in es.items()},'readers':{k:model_hash(v) for k,v in rs.items()}}
        for mode,(es,rs) in pop.items()}

def run(output):
    setup();output.mkdir(parents=True,exist_ok=False)
    m,t,_=load_source_offline();require(model_hash(m)==SOURCE,'exact frozen native source')
    m.eval().requires_grad_(False);labels=target_ids(t);tasks=cohort()
    r=dict(contract=CONTRACT,status='TRAINING',cohort=tasks,cohort_sha256=pin(tasks),source_sha256=SOURCE,
        files={},training={},admission=False)
    cache=[{**q,**capture(m,t,q['prompt'])} for q in tasks['train']]
    r['train_state_pins']=[dict(id=q['id'],sequence_sha256=tensor_hash(q['sequence']),target_sha256=tensor_hash(q['target'])) for q in cache]
    pop={}
    for mode in MODES:
        es={};rs={}
        for i,owner in enumerate(RULES):
            torch.manual_seed(SEED+i);e,reader=make(owner,mode)
            rec=fit(m,e,reader,mode,cache,owner,labels);r['training'][mode+'-'+owner]=rec
            require(rec['before']!=rec['after'] and (reader is None or rec['reader_before']!=rec['reader_after']),
                'actual core and reader updates')
            es[owner]=e
            if reader:rs[owner]=reader
        pop[mode]=(es,rs)
    for k in RULES:require(len({r['training'][m+'-'+k]['before'] for m in MODES})==1,'same core initialization')
    del cache;save_material(output,r,pop);r['frozen_pins']=pins(pop)
    r['held']=evaluate(m,t,tasks['held'],pop,labels)
    require(pins(pop)==r['frozen_pins'] and model_hash(m)==SOURCE,'frozen held cores/readers/source')
    r.update(status='COMPLETED',totals=summarize(r['held']),explicit_control=explicit_totals(r['held']),
        side_training_steps=STEPS*len(MODES)*len(RULES),native_full_prompt_forwards=108,native_core_training_steps=0,
        native_generation_calls=0,attention_extra_parameters=True,semantic_generalization_proven=False,admission=False)
    dump(output/'report.json',r)

def cold(output):
    setup();r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['status']=='COMPLETED' and r['cohort']==cohort() and r['cohort_sha256']==pin(cohort()),'exact cohort')
    m,t,_=load_source_offline();require(model_hash(m)==SOURCE,'exact frozen source')
    pop=restore(output,r);rows=evaluate(m,t,cohort()['held'],pop,target_ids(t))
    require(rows==r['held'] and pins(pop)==r['frozen_pins'] and model_hash(m)==SOURCE,'exact native cold sequence comparison')
    dump(output/'cold.json',dict(contract=CONTRACT,cold_exact=True,report_sha256=sha((output/'report.json').read_bytes()),
        training_steps=0,native_full_prompt_forwards=52,admission=False))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('download-model','run','cold'))
    p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='download-model':setup();load_source()
    elif a.phase=='run':run(a.output)
    else:cold(a.output)
