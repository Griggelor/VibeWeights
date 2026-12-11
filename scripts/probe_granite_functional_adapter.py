"""ABA A4d: functional gradient alignment in real frozen Granite suffix.

Same rank and optimizer budget; compare structural-only against functional
objective, with a self-only functional control. Fresh prompt families and
two new native layer pairs; final-layer logits are preservation, not new
semantic competence. Target layer still executed/discarded.
"""
import argparse,hashlib,json,random
from pathlib import Path
import torch
from safetensors.torch import save_file,load_file
from probe_granite_sparse_fragment import MODEL,REV
from probe_granite_learned_residual import load_source,load_source_offline,reference,hidden,input_hidden,replacement,two_hooks,kl,objective
from probe_bootstrap_family_comparison import model_hash,tensor_hash
from probe_real_language_baselines import sha_file
from probe_cold_operation_qualification import dump
from vibeweights.adapter_constructor import make_candidate,candidate_residual
from vibeweights.functional_alignment import functional_alignment

OPS=((11,20),(17,22))
TRAIN=('Describe the purpose of a rain barrel.','Explain how a paper clip holds sheets.',
       'Why does a sponge absorb water?','Describe the difference between a violin and a flute.',
       'Warum wird ein Löffel aus Metall warm?','Erkläre die Funktion eines Flaschenöffners.',
       'Was ist der Unterschied zwischen einem Bach und einem See?','Beschreibe eine Seilbahn.')
HELD=('How would someone distinguish a reliable observation from a coincidence?',
      'Describe how a group might distribute a shared resource fairly.',
      'Explain what happens if a recipe lists an ingredient but no amount.',
      'Wie kann ein Gegenbeispiel eine allgemeine Regel widerlegen?',
      'Beschreibe, warum zwei Wegbeschreibungen unterschiedlich sein können.',
      'Was bedeutet es, wenn eine Information noch nicht bestätigt ist?')
ARMS=('structural','functional','self-functional')
SEED=303;STEPS=24;WEIGHT=.25
COHORT=hashlib.sha256(json.dumps([OPS,TRAIN,HELD],ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

def native(model,tok,text,op,adapter,arm,*,grad=False):
    state={};calls=[0,0]
    def source(_m,args,kwargs,out):
        calls[0]+=1;state['s']=(hidden(out)-input_hidden(args,kwargs)).detach()
    def target(_m,args,kwargs,out):
        calls[1]+=1;pre=input_hidden(args,kwargs).detach()
        src=pre if arm=='self-functional' else state['s']
        if arm=='shuffle':src=src.roll(31,dims=-1)
        delta=candidate_residual('skip' if adapter is None else 'raw32',adapter,src,pre)
        state['delta']=delta
        return replacement(out,pre+delta)
    x=tok.apply_chat_template([{'role':'user','content':text}],tokenize=True,add_generation_prompt=True,
        return_dict=True,return_tensors='pt')
    if not 1<=x['input_ids'].shape[1]<=128 or not torch.all(x['attention_mask']==1):
        raise RuntimeError('native token budget')
    with two_hooks(model,*op,source,target),torch.set_grad_enabled(grad):
        scores=model(**x,use_cache=False).logits[0,-1].float()
    if calls!=[1,1] or not torch.isfinite(scores).all():raise RuntimeError('native calls/logits')
    return scores,state['delta']

def fit(model,tok,op,cache,arm,dim):
    torch.manual_seed(SEED);a=make_candidate('raw32',dim,dim)
    start=model_hash(a);opt=torch.optim.AdamW(a.parameters(),lr=.002,weight_decay=.001)
    samples=[];native_steps=0
    order=list(range(len(cache)))
    for i in range(STEPS):
        if i%len(cache)==0:random.Random(SEED+i).shuffle(order)
        j=order[i%len(cache)];r=cache[j];opt.zero_grad(set_to_none=True)
        if arm=='structural':
            delta=candidate_residual('raw32',a,r['source'],r['pre'])
            loss=objective(delta,r['delta'])
        else:
            scores,delta=native(model,tok,TRAIN[j],op,a,arm,grad=True)
            loss,k,s=functional_alignment(r['logits'],scores,delta,r['delta'],structural_weight=WEIGHT)
            native_steps+=1
        if not torch.isfinite(loss):raise RuntimeError('training nonfinite')
        loss.backward()
        if any(p.grad is not None for p in model.parameters()):raise RuntimeError('frozen gradient leak')
        if not any(p.grad is not None and torch.isfinite(p.grad).all() and p.grad.abs().max()>0 for p in a.parameters()):
            raise RuntimeError('missing adapter gradient')
        torch.nn.utils.clip_grad_norm_(a.parameters(),1.);opt.step()
        if i%4==0 or i==STEPS-1:samples.append(float(loss.detach()))
    a.eval().requires_grad_(False)
    return a,dict(steps=STEPS,native_gradient_steps=native_steps,before=start,after=model_hash(a),loss_samples=samples)

def evaluate(model,tok,all_adapters):
    rows=[]
    for op in OPS:
        for i,text in enumerate(HELD):
            r=reference(model,tok,text,*op);entry=dict(op=list(op),case=i,ref=tensor_hash(r['logits']),arms={})
            for arm in ('skip',*ARMS,'shuffle'):
                a=None if arm=='skip' else all_adapters[op]['functional' if arm=='shuffle' else arm]
                scores,d=native(model,tok,text,op,a,arm)
                entry['arms'][arm]=dict(kl=kl(r['logits'],scores),residual_error=float(objective(d,r['delta'])),
                    top1_match=int(scores.argmax())==int(r['logits'].argmax()),logit_sha256=tensor_hash(scores),delta_sha256=tensor_hash(d))
            rows.append(entry)
    return rows

def summary(rows):
    return {arm:dict(kl=sum(r['arms'][arm]['kl'] for r in rows)/len(rows),
        residual_error=sum(r['arms'][arm]['residual_error'] for r in rows)/len(rows),
        top1_matches=sum(r['arms'][arm]['top1_match'] for r in rows)) for arm in rows[0]['arms']}

def train(folder):
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev303-native-functional-adapter-v1',cohort=COHORT,model=MODEL,revision=REV,
        steps_per_arm=STEPS,structural_weight=WEIGHT,semantic_gain_pass=False,foreign_assimilation_pass=False,promotion=False)
    try:
        model,tok,_=load_source();start=model_hash(model);dim=model.config.hidden_size
        report.update(source_state_before=start,hidden_size=dim,materials={},training={})
        all_adapters={}
        for op in OPS:
            cache=[reference(model,tok,t,*op) for t in TRAIN];all_adapters[op]={}
            for arm in ARMS:
                a,fit_report=fit(model,tok,op,cache,arm,dim)
                key=f'{op[0]}-{op[1]}-{arm}';p=folder/(key+'.safetensors');save_file(a.state_dict(),p)
                report['materials'][key]=dict(file=sha_file(p),state=model_hash(a));report['training'][key]=fit_report
                all_adapters[op][arm]=a
        dump(folder/'preheld.json',dict(cohort=COHORT,materials=report['materials'],training=report['training']))
        report['preheld_sha256']=sha_file(folder/'preheld.json')
        rows=evaluate(model,tok,all_adapters);s=summary(rows)
        unchanged=model_hash(model)==start and all(model_hash(a)==report['materials'][f'{op[0]}-{op[1]}-{arm}']['state']
                         for op,adapters in all_adapters.items() for arm,a in adapters.items())
        functional=all(sum(r['arms']['functional']['kl'] for r in rows if r['op']==list(op))
                    <sum(r['arms']['structural']['kl'] for r in rows if r['op']==list(op)) for op in OPS)
        specific=s['functional']['kl']<min(s['self-functional']['kl'],s['shuffle']['kl'])
        retention=s['functional']['top1_matches']>=s['structural']['top1_matches']
        report.update(status='COMPLETED',rows=rows,summary=s,source_unchanged=unchanged,
            functional_objective_gate=functional,source_specific_gate=specific,top1_retention_gate=retention,
            bounded_functional_gate=unchanged and functional and specific and retention)
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(folder/'report.json',report)

def cold(folder):
    r=json.loads((folder/'report.json').read_text(encoding='utf-8'))
    if r['status']!='COMPLETED' or r['cohort']!=COHORT or sha_file(folder/'preheld.json')!=r['preheld_sha256']:
        raise RuntimeError('cold report pin')
    model,tok,_=load_source_offline()
    if model_hash(model)!=r['source_state_before']:raise RuntimeError('cold source')
    adapters={}
    for op in OPS:
        adapters[op]={}
        for arm in ARMS:
            key=f'{op[0]}-{op[1]}-{arm}';p=folder/(key+'.safetensors');pin=r['materials'][key]
            if sha_file(p)!=pin['file']:raise RuntimeError('cold material')
            a=make_candidate('raw32',r['hidden_size'],r['hidden_size'])
            a.load_state_dict(load_file(p),strict=True);a.eval().requires_grad_(False)
            if model_hash(a)!=pin['state']:raise RuntimeError('cold state')
            adapters[op][arm]=a
    rows=evaluate(model,tok,adapters);exact=rows==r['rows'] and model_hash(model)==r['source_state_before']
    dump(folder/'cold.json',dict(cold_exact=exact,rows=rows,training_steps=0))
    if not exact:raise RuntimeError('cold mismatch')

def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('train','cold'),required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    torch.set_num_threads(2);torch.manual_seed(SEED)
    (train if a.phase=='train' else cold)(a.output)
if __name__=='__main__':main()
