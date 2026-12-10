"""Dev342: locally learned shared field metric, frozen native operand source.
Research-only explicit span diagnostic; not a production router or dev337 waiver.
"""
import argparse
import hashlib
import json
import math
import random
from collections import defaultdict
from pathlib import Path
import probe_phi_latent_operand_binding as prior_probe

PINS={
 'report.json':'c78d631803a6b0fdf7eb3ff29341174d664aefb1ea54b186a074ab004ed49ff6',
 'preheld.json':'bdaccdb4cab8cf301667fe359f3e647bf15f2f628c961e687fc6661326e29c98',
 'cold.json':'d2f9f1104d09713c57f19b9d28c96af4db1b9ce5219455994e348fe4dc1615aa'}
SOURCE=prior_probe.SOURCE
SEED=342
STEPS=120
WIDTH=64
LR=.003
MODES=('native','embedding_control','shuffled_control','direct_middle','direct_embedding','literal','lexical')
BASELINES=MODES[1:]
# Related but distinct fields, including lexical overlap in wrong-field cases.
FIELDS={
 'train':(
 (('inlet pressure','outlet pressure'),('intake force per area','discharge force per area')),
 (('retail price','wholesale price'),('shop selling price','bulk purchase price')),
 (('day shift','night shift'),('daytime duty','overnight duty')),
 (('battery capacity','battery voltage'),('stored charge','electrical potential')),
 (('departure gate','arrival gate'),('outbound boarding point','inbound terminal point')),
 (('floor area','wall area'),('ground surface size','vertical surface size')),
 (('gross revenue','net revenue'),('total receipts','receipts after deductions')),
 (('input current','output current'),('incoming amperage','outgoing amperage'))),
 'validation':(
 (('forward gear','reverse gear'),('ahead transmission setting','backward transmission setting')),
 (('wet weight','dry weight'),('mass with moisture','mass without moisture')),
 (('delivery date','order date'),('receipt day','purchase day')),
 (('upper limit','lower limit'),('highest permitted value','lowest permitted value'))),
 'held':(
 (('maximum load','minimum load'),('greatest allowable burden','least allowable burden')),
 (('rental fee','service fee'),('hire charge','maintenance charge')),
 (('ambient humidity','internal humidity'),('surrounding moisture level','inside moisture level')),
 (('departure port','arrival port'),('outgoing harbor','incoming harbor')),
 (('principal balance','interest balance'),('outstanding borrowed amount','accrued finance charge')),
 (('left clearance','right clearance'),('space on the left side','space on the right side')))}
NAMES={
 'train':(('Aldurek','Benvoti'),('Cerovin','Dalnaku'),('Evrali','Fentoru'),('Galdemi','Hervaku'),
          ('Ivrano','Jeldari'),('Kovruni','Lestavo'),('Merdali','Nuvoren'),('Oltari','Pevruni')),
 'validation':(('Qeldari','Ravonel'),('Sertavi','Tuvrali'),('Uldavor','Vernaki'),('Wemrali','Xovtari')),
 'held':(('Yelvori','Zandemi'),('Arvelon','Bretaki'),('Cevrali','Dornavi'),
         ('Eltravi','Fovlani'),('Gervaki','Heltori'),('Irnavi','Jovrali'))}
TEMPLATES={
 'train':(('Value {value}; record owner {name}; property {field}.','Entry {name}, {field} = {value}.'),
          ('Return the {field} for {name}.','Find {name} and report its {field}.')),
 'validation':(('Stored item {value} belongs to {name}, in field {field}.','For subject {name}, the recorded {field} is {value}.'),
               ('What is the recorded {field} of {name}?','Look up {name}; which {field} is listed?')),
 'held':(('Registry lists {value} for {name} under {field}.','The attribute {field} of {name} has entry {value}.'),
         ('For record {name}, retrieve the {field}.','Which {field} belongs to the entry for {name}?'))}
VALUES=('vexa','jupo')
COHORT=hashlib.sha256(json.dumps([PINS,SEED,STEPS,WIDTH,LR,FIELDS,NAMES,TEMPLATES,VALUES,MODES],
 sort_keys=True,separators=(',',':')).encode()).hexdigest()
require=prior_probe.require
read=prior_probe.read
dump=prior_probe.dump
sha=prior_probe.sha

def corpus(split):
    result=[]
    rt,qt=TEMPLATES[split]
    for i,((fields,aliases),names) in enumerate(zip(FIELDS[split],NAMES[split])):
        records=[];queries=[]
        for e,name in enumerate(names):
            for f,field in enumerate(fields):
                for world in (0,1):
                    records.append(dict(id=f'r{e}{f}{world}',entity=e,field=f,world=world,name=name,
                        phrase=field,text=rt[world].format(name=name,field=field,value=VALUES[e^f^world])))
                for alias in (False,True):
                    phrase=aliases[f] if alias else field
                    queries.append(dict(id=f'q{e}{f}{int(alias)}',entity=e,field=f,alias=alias,name=name,
                        phrase=phrase,text=qt[e^f].format(name=name,field=phrase)))
        result.append(dict(family=i,records=records,queries=queries))
    return result

def preflight():
    names=set();phrases=set();texts=set()
    old_names={n for fams in prior_probe.FAMILIES.values() for f in fams for n in f[:2]}
    old_phrases={s for fams in prior_probe.FAMILIES.values() for f in fams for s in f[2]+f[3]}
    for split,n in [('train',8),('validation',4),('held',6)]:
        require(len(FIELDS[split])==len(NAMES[split])==n,'family count')
        for fam in corpus(split):
            ns={r['name'] for r in fam['records']}
            ps={r['phrase'] for r in fam['queries']}
            require(len(ns)==2 and len(ps)==4 and not ns&(names|old_names)
                    and not ps&(phrases|old_phrases),'identity separation')
            names.update(ns);phrases.update(ps)
            require(len(fam['records'])==len(fam['queries'])==8,'cohort shape')
            for x in fam['records']+fam['queries']:
                require(x['text'] not in texts,'duplicate text')
                texts.add(x['text'])
                prior_probe.span(x['text'],x['name'])
                prior_probe.span(x['text'],x['phrase'])
            for q in fam['queries']:
                require(sum(r['field']==q['field'] for r in fam['records'])==4,'balanced field pairs')
    return len(texts)

def dependency(folder):
    for n,h in PINS.items():
        require(sha(folder/n)==h,'dev341 pinned '+n)
    r,p,c=(read(folder/n) for n in ('report.json','preheld.json','cold.json'))
    require(r['status']=='COMPLETED' and not r['diagnostic_pass'] and r['source_unchanged'] and
        r['source']==p['source']==c['source'] and r['source']['state_sha256']==SOURCE and
        r['preheld_sha256']==PINS['preheld.json'] and r['validation']==p['validation'] and
        r['decision']==p['decision'] and r['decision']['selected']=='middle' and c['cold_exact'] and
        r['held']==c['held'] and r['held_summaries']==c['held_summaries'] and
        r['training_steps']==p['training_steps']==c['training_steps']==0 and
        not r['admission'] and not r['dev337_gate_waiver'],'prior contract')
    return r['source']

def capture(model,tok,split):
    import torch
    features=[];pairs=[];vectors={'middle':[], 'embedding':[]}
    for fam in corpus(split):
        indices={};states={}
        for row in fam['records']+fam['queries']:
            v,receipt=prior_probe.encode_operands(model,tok,row)
            indices[row['id']]=len(features);states[row['id']]=v
            for m in vectors: vectors[m].append(v[m]['field'])
            features.append(dict(family=fam['family'],**row,**receipt))
        for q in fam['queries']:
            for r in fam['records']:
                qid,rid=q['id'],r['id'];a,b=states[qid],states[rid]
                pair=dict(family=fam['family'],query=qid,record=rid,alias=q['alias'],
                     entity_match=q['entity']==r['entity'],field_match=q['field']==r['field'],
                     entity_score=float(torch.dot(a['middle']['entity'],b['middle']['entity'])),
                     scores={'direct_middle':float(torch.dot(a['middle']['field'],b['middle']['field'])),
                       'direct_embedding':float(torch.dot(a['embedding']['field'],b['embedding']['field'])),
                       'literal':float(q['phrase']==r['phrase']),
                       'lexical':prior_probe.lexical(q['phrase'],r['phrase'])})
                pairs.append((indices[qid],indices[rid],pair))
        print(split,fam['family'],len(features),flush=True)
    require(len(features)==16*len(FIELDS[split]),'native forward count')
    return features,pairs,{m:torch.stack(v) for m,v in vectors.items()}

def tensor_pairs(pairs):
    import torch
    a=torch.tensor([p[0] for p in pairs]);b=torch.tensor([p[1] for p in pairs])
    y=torch.tensor([float(p[2]['field_match']) for p in pairs])
    return a,b,y

def shuffle_labels(pairs):
    # deterministic per-family permutation, preserves positive counts, only training.
    y=[float(p[2]['field_match']) for p in pairs];indices=defaultdict(list)
    for i,p in enumerate(pairs): indices[p[2]['family']].append(i)
    rng=random.Random(SEED)
    for ids in indices.values():
        labels=[y[i] for i in ids];rng.shuffle(labels)
        for i,v in zip(ids,labels):y[i]=v
    require(any(y[i]!=float(p[2]['field_match']) for i,p in enumerate(pairs)),'shuffle identity')
    return y

def project(v,w):
    import torch
    return torch.nn.functional.normalize(v@w.T,dim=-1,eps=1e-8)

def train(v,pairs,shuffled=False):
    import torch
    from probe_native_bootstrap_comparison import tensor_hash
    a,b,y=tensor_pairs(pairs)
    if shuffled:y=torch.tensor(shuffle_labels(pairs))
    generator=torch.Generator().manual_seed(SEED)
    initial=torch.randn(WIDTH,v.shape[1],generator=generator)/math.sqrt(v.shape[1])
    w=torch.nn.Parameter(initial.clone());opt=torch.optim.Adam([w],lr=LR)
    losses=[]
    for step in range(STEPS):
        opt.zero_grad(set_to_none=True)
        z=project(v,w)
        sim=(z[a]*z[b]).sum(-1)
        loss=torch.nn.functional.binary_cross_entropy_with_logits(8*(sim-.25),y)
        require(bool(torch.isfinite(loss)),'finite loss')
        loss.backward()
        require(w.grad is not None and bool(torch.isfinite(w.grad).all()),'finite gradient')
        opt.step();require(bool(torch.isfinite(w).all()),'finite weight')
        losses.append(float(loss.detach()))
    result=w.detach().clone()
    require(tensor_hash(initial)!=tensor_hash(result),'no weight update')
    return result,dict(steps=len(losses),losses=losses,initial_sha256=tensor_hash(initial),
                       final_sha256=tensor_hash(result),parameters=result.numel())

def score(pairs,vectors,weights):
    import torch
    a,b,_=tensor_pairs(pairs)
    mapping={'native':'middle','embedding_control':'embedding','shuffled_control':'middle'}
    rows=[dict(p[2],scores=dict(p[2]['scores'])) for p in pairs]
    for mode,source in mapping.items():
        with torch.inference_mode():
            z=project(vectors[source],weights[mode]);s=(z[a]*z[b]).sum(-1).tolist()
        for row,x in zip(rows,s):row['scores'][mode]=x
    require(all(math.isfinite(x) and -1.00001<=x<=1.00001 for row in rows
            for x in (*row['scores'].values(),row['entity_score'])),'finite scores')
    return rows

def calibrate(rows,mode,key):
    labels=[r[key+'_match'] for r in rows]
    s=[r['entity_score'] if key=='entity' else r['scores'][mode] for r in rows]
    pos=sum(labels);neg=len(labels)-pos
    require(pos and neg,'both classes')
    return max(prior_probe.THRESHOLDS,key=lambda t:(
        (sum(x>=t and y for x,y in zip(s,labels))/pos+
         sum(x<t and not y for x,y in zip(s,labels))/neg)/2,t))

def summary(rows,mode,th):
    groups=defaultdict(list);families=defaultdict(lambda:{'exact':[0,0],'alias':[0,0]})
    total={'exact':[0,0],'alias':[0,0]};field={'exact':[0,0],'alias':[0,0]}
    for r in rows:
        key='alias' if r['alias'] else 'exact'
        e=(r['entity_score']>=th['entity'])==r['entity_match']
        f=(r['scores'][mode]>=th['field'])==r['field_match']
        groups[r['family'],r['query'],key].append((e,f))
        field[key][0]+=int(f);field[key][1]+=1
    for (fam,q,key),xs in groups.items():
        require(len(xs)==8,'complete paired query')
        good=all(e and f for e,f in xs)
        for obj in (total,families[str(fam)]):
            obj[key][0]+=int(good);obj[key][1]+=1
    return dict(total=total,families=dict(families),field=field)

def evaluate(rows,thresholds):
    return {m:summary(rows,m,thresholds[m]) for m in MODES}

def gate(summaries):
    def frac(m,k):
        a,b=summaries[m]['total'][k];return a/b
    native=summaries['native']
    return (all(frac('native',k)>=.875 for k in ('exact','alias')) and
        all(a/b>=.75 for f in native['families'].values() for a,b in f.values()) and
        all(frac('native','alias')-frac(b,'alias')>=.125 for b in BASELINES))

def run(out,prior):
    from probe_native_bootstrap_comparison import load_candidate,model_hash,tensor_hash
    from safetensors.torch import save_file
    import torch
    source=dependency(prior);preflight();out.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev342-local-field-metric-v1',cohort=COHORT,training_steps=0,
        admission=False,dev337_gate_waiver=False,semantic_gain_pass=False,assimilation_pass=False)
    try:
        model,tok,info=load_candidate('phi',expected=source);report['source']=info
        tf,tp,tv=capture(model,tok,'train');weights={};logs={}
        for mode,view,shuffled in [('native','middle',False),('embedding_control','embedding',False),
                                  ('shuffled_control','middle',True)]:
            weights[mode],logs[mode]=train(tv[view],tp,shuffled)
        report['training_steps']=sum(x['steps'] for x in logs.values())
        require(report['training_steps']==3*STEPS,'training budget')
        save_file(weights,str(out/'field_metrics.safetensors'))
        report.update(training=dict(features=tf,rows=score(tp,tv,weights),logs=logs),
                      weights_sha256=sha(out/'field_metrics.safetensors'))
        vf,vp,vv=capture(model,tok,'validation');vr=score(vp,vv,weights)
        entity=calibrate(vr,'native','entity')
        th={m:dict(entity=entity,field=calibrate(vr,m,'field')) for m in MODES}
        vs=evaluate(vr,th)
        report['validation']=dict(features=vf,rows=vr,summary=vs)
        report['thresholds']=th
        dump(out/'preheld.json',dict(cohort=COHORT,source=info,validation=report['validation'],
             thresholds=th,weights_sha256=report['weights_sha256'],training_steps=report['training_steps']))
        report['preheld_sha256']=sha(out/'preheld.json')
        hf,hp,hv=capture(model,tok,'held');hr=score(hp,hv,weights);hs=evaluate(hr,th)
        unchanged=model_hash(model)==info['state_sha256'];require(unchanged,'source changed')
        report.update(status='COMPLETED',held=dict(features=hf,rows=hr,summary=hs),
            source_unchanged=unchanged,diagnostic_pass=gate(vs) and gate(hs))
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(out/'report.json',report)

def cold(out,prior):
    from probe_native_bootstrap_comparison import load_candidate,model_hash,tensor_hash
    from safetensors.torch import load_file
    source=dependency(prior);r=read(out/'report.json');p=read(out/'preheld.json')
    require(r['status']=='COMPLETED' and r['cohort']==p['cohort']==COHORT and
        r['source']==p['source']==source and r['validation']==p['validation'] and
        r['thresholds']==p['thresholds'] and r['preheld_sha256']==sha(out/'preheld.json') and
        r['weights_sha256']==p['weights_sha256']==sha(out/'field_metrics.safetensors') and
        r['training_steps']==p['training_steps']==3*STEPS,'cold report binding')
    weights=load_file(str(out/'field_metrics.safetensors'))
    require(set(weights)=={'native','embedding_control','shuffled_control'} and all(
        tensor_hash(w)==r['training']['logs'][m]['final_sha256'] for m,w in weights.items()),'material identity')
    model,tok,info=load_candidate('phi',offline=True,expected=source)
    f,pairs,v=capture(model,tok,'held');rows=score(pairs,v,weights)
    held=dict(features=f,rows=rows,summary=evaluate(rows,r['thresholds']))
    exact=held==r['held'] and model_hash(model)==info['state_sha256']
    dump(out/'cold.json',dict(cold_exact=exact,held=held,source=info,
        weights_sha256=r['weights_sha256'],training_steps=0))
    require(exact,'cold mismatch')

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--phase',required=True,choices=('check','run','cold'))
    parser.add_argument('--prior',type=Path);parser.add_argument('--output',type=Path)
    a=parser.parse_args()
    if a.phase=='check':print(preflight());return
    require(a.prior is not None and a.output is not None,'paths')
    import torch
    torch.set_num_threads(2);torch.manual_seed(SEED)
    (run if a.phase=='run' else cold)(a.output,a.prior)

if __name__=='__main__':main()

