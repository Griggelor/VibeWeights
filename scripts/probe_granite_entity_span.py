"""ABA A3t: isolate entity extent from frozen identity representation.

Single relevant entity query, no domain gate or answer generation. Gold
span arm is explicitly oracle-assisted diagnostic only. Both learned
locator variants are independent of identity and evaluated on fresh
near-name mutations. No change to prior material or active inference.
"""
import argparse,hashlib,json,random
from pathlib import Path
import torch
from torch.nn import functional as F
from safetensors.torch import save_file,load_file
from probe_granite_native_association import (MODEL,REV,SOURCE,load_source,load_source_offline,
    capture,encode,model_hash,tensor_hash,sha_file,dump)
from probe_granite_contextual_memory import PINS,PRIOR_PINS,NAMES,TOTAL,OLD,load_frozen,verify_frozen
from vibeweights.native_entity_span import NativeEntitySpanLocator,whole_span_scores,span_posterior

SEED=327;STEPS=180;WIDTH=32;SPAN=8
MODES=('inside','neighbors')
TEMPLATES={
 'train':('In the imaginary register, retrieve the material recorded for {name}. Answer with its entry or unknown.',
          'What is the stored substance of fictional object {name}? Supply only the recorded field.',
          'Read the material entry assigned to invented item {name}, or say unknown if it has no entry.'),
 'cal':('Report the material assigned to {name} in the fictional stock ledger. If absent, answer unknown.',
        'For imaginary record {name}, identify its stored substance. Return the field value.'),
 'val':('Consult the invented catalog and return the listed material of {name}. If no record exists, use unknown.',
        'Which substance is stored in the imaginary register for object {name}? Give its entry.'),
 'held':('Read from the made-up inventory the substance recorded under {name}. Use unknown if unlisted.',
         'What does the fictional material ledger record for item {name}? Return its field value.')}
VARIANTS={'train':('xelo','pri'), 'cal':('uvo',), 'val':('keth',), 'held':('zumi','qer')}
GRID_T=(-4.,-2.,0.,2.,4.);GRID_M=(-2.,0.,2.)
COHORT=hashlib.sha256(json.dumps([NAMES,TEMPLATES,VARIANTS,GRID_T,GRID_M,STEPS],sort_keys=True,
    ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

def cohort(split):
    rows=[]
    for i,name in enumerate(NAMES):
        for j,t in enumerate(TEMPLATES[split]):
            rows.append(dict(id=f'known-{i}-{j}',template=j,prompt=t.format(name=name),
                category='old' if i<len(OLD) else 'new',slot=i))
    for i,name in enumerate(NAMES):
        for k,v in enumerate(VARIANTS[split]):
            # Independent affixes and both directions, no literal matching in model.
            other=v+name if (i+k)%2 else name+v
            for j,t in enumerate(TEMPLATES[split]):
                rows.append(dict(id=f'unknown-{i}-{k}-{j}',template=j,prompt=t.format(name=other),
                    category='unknown',slot=TOTAL))
    return rows

@torch.no_grad()
def capture_rows(model,tok,rows,e):
    # Token interval labels from controlled same-template variation only.
    # Held labels are used for scoring/oracle arm, never learned inference.
    out=[]
    for j in sorted({r['template'] for r in rows}):
        rs=[r for r in rows if r['template']==j]
        seq=[encode(tok,r['prompt']) for r in rs];n=min(map(len,seq));lo=0;tail=0
        while lo<n and len({s[lo] for s in seq})==1:lo+=1
        while tail<n-lo and len({s[-1-tail] for s in seq})==1:tail+=1
        for r,ids in zip(rs,seq):
            hi=len(ids)-tail
            if not 1<=hi-lo<=SPAN:raise RuntimeError('reference span budget')
            state=capture(model,ids,1)
            _,_,route,slot=e.address(state)
            out.append({**r,'state':state,'gold_span':(lo,hi),'prior_route':int(route[0]),
                'prior_slot':int(slot[0]),'state_sha256':tensor_hash(state)})
    return out

def fit(rows,dim,mode):
    torch.manual_seed(SEED);a=NativeEntitySpanLocator(dim,width=WIDTH,max_span=SPAN,neighbors=mode=='neighbors')
    opt=torch.optim.AdamW(a.parameters(),lr=.001,weight_decay=.001);initial=model_hash(a)
    rng=random.Random(SEED);order=list(range(len(rows)));rng.shuffle(order);losses=[]
    for step in range(STEPS):
        if step and step%len(order)==0:rng.shuffle(order)
        row=rows[order[step%len(order)]];opt.zero_grad(set_to_none=True)
        s,b=a(row['state'])
        target=torch.tensor([b.index(row['gold_span'])])
        loss=F.cross_entropy(s,target)
        if not torch.isfinite(loss):raise RuntimeError('span loss')
        loss.backward();torch.nn.utils.clip_grad_norm_(a.parameters(),1.);opt.step()
        if step%20==0 or step==STEPS-1:losses.append(float(loss.detach()))
    return a.eval().requires_grad_(False),dict(steps=STEPS,before=initial,after=model_hash(a),losses=losses,
        practice_rows=len(rows))

@torch.no_grad()
def raw(rows,e,a=None):
    out=[]
    for r in rows:
        if a is None:span=r['gold_span']
        else:
            s,b=a(r['state']);span=b[int(s[0].argmax())]
        out.append(dict(**{k:v for k,v in r.items() if k not in ('state','gold_span')},
            gold_span=list(r['gold_span']),span=list(span),
            old_scores=whole_span_scores(e.parent,r['state'],span).tolist(),
            new_scores=whole_span_scores(e.addition,r['state'],span).tolist()))
    return out

def configs(e):
    return tuple((float(b.threshold),float(b.margin)) for b in (e.parent,e.addition))

def decide(r,config,dt,dm):
    slots=[]
    for key,(t,m) in zip(('old_scores','new_scores'),config):
        p=span_posterior(torch.tensor(r[key],dtype=torch.float32),t+dt,max(0.,m+dm))
        slots.append((int(p.argmax()),p.numel()-1))
    (i,o),(j,n)=slots
    route=int(i!=o)+2*int(j!=n)
    return route,i if route==1 else o+j if route==2 else o+n

def assess(rows,config,dt=0.,dm=0.,prior=False):
    out=[]
    for r in rows:
        route,slot=(r['prior_route'],r['prior_slot']) if prior else decide(r,config,dt,dm)
        correct=route=={'old':1,'new':2,'unknown':0}[r['category']] and slot==r['slot']
        out.append(dict(**r,route=route,predicted=slot,correct=correct,span_exact=r['span']==r['gold_span']))
    summary={}
    for k in ('old','new','unknown'):
        rr=[r for r in out if r['category']==k]
        summary[k]=sum(r['correct'] for r in rr);summary[k+'_total']=len(rr)
        if not prior:summary[k+'_span_exact']=sum(r['span_exact'] for r in rr)
    summary['collisions']=sum(r['route']==3 for r in out)
    return out,summary

def calibrate(rows,config):
    grid=[]
    for dt in GRID_T:
        for dm in GRID_M:
            _,s=assess(rows,config,dt,dm)
            balance=sum(s[k]/s[k+'_total'] for k in ('old','new','unknown'))
            grid.append((balance,s['old']+s['new'],s['unknown'],-s['collisions'],-abs(dt)-abs(dm),dt,dm))
    return max(grid)[-2:]

def qualified(s):
    return (s['old']/s['old_total']>=.875 and s['new']/s['new_total']>=.875
            and s['unknown']/s['unknown_total']>=.875 and s['collisions']==0)

def localization(s):
    return all(s[k+'_span_exact']/s[k+'_total']>=.875 for k in ('old','new','unknown'))

def evaluation(rows,e,models,calibrations):
    config=configs(e);raws={'oracle':raw(rows,e),**{m:raw(rows,e,a) for m,a in models.items()}}
    result={'prior':dict(zip(('rows','summary'),assess(raws['oracle'],config,prior=True)))}
    for mode,rs in raws.items():
        fixed=assess(rs,config);dt,dm=calibrations[mode]
        calibrated=assess(rs,config,dt,dm)
        result[mode]=dict(fixed_summary=fixed[1],rows=calibrated[0],summary=calibrated[1],offsets=[dt,dm])
    return result

def run(folder,old_folder,growth_folder,unknown_folder):
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev327-entity-span-localization-v1',cohort=COHORT,model=MODEL,revision=REV,
        prior_pins={k:list(v) for k,v in PRIOR_PINS.items()},frozen_pins={k:list(v) for k,v in PINS.items()},
        materials={},training={},admission=False,autonomous_growth_pass=False,assimilation_pass=False,
        semantic_recall_pass=False,oracle_diagnostic_only=True)
    try:
        model,tok,_=load_source();start=model_hash(model);dim=model.config.hidden_size
        if start!=SOURCE:raise RuntimeError('source pin')
        report.update(source_state_before=start,hidden_size=dim)
        prompts=[r['prompt'] for split in TEMPLATES for r in cohort(split)]
        if len(set(prompts))!=len(prompts):raise RuntimeError('duplicate split prompts')
        for name,path in [('world-a',old_folder),('world-b',old_folder),('new-a',growth_folder),('new-b',growth_folder),('domain',unknown_folder),('renderer',unknown_folder)]:
            p=name+'.safetensors';(folder/p).write_bytes((path/p).read_bytes())
        extensions,unknown=load_frozen(folder,dim);e=extensions['a']
        train,cal,val=[capture_rows(model,tok,cohort(split),e) for split in ('train','cal','val')]
        models={}
        for mode in MODES:
            a,rec=fit(train,dim,mode);models[mode]=a;report['training'][mode]=rec
            p=folder/(mode+'.safetensors');save_file(a.state_dict(),str(p))
            report['materials'][mode]=dict(file=sha_file(p),state=model_hash(a))
        calraw={'oracle':raw(cal,e),**{m:raw(cal,e,a) for m,a in models.items()}}
        offsets={m:calibrate(rs,configs(e)) for m,rs in calraw.items()}
        report['calibration']=evaluation(cal,e,models,offsets)
        report['validation']=evaluation(val,e,models,offsets)
        report['offsets']={m:list(v) for m,v in offsets.items()}
        dump(folder/'preheld.json',dict(cohort=COHORT,prior_pins=report['prior_pins'],frozen_pins=report['frozen_pins'],
            materials=report['materials'],training=report['training'],calibration=report['calibration'],
            validation=report['validation'],offsets=report['offsets']))
        report['preheld_sha256']=sha_file(folder/'preheld.json')
        test=capture_rows(model,tok,cohort('held'),e)
        held=evaluation(test,e,models,offsets);v=report['validation'];s=held['neighbors']['summary']
        unchanged=model_hash(model)==start and verify_frozen(extensions,unknown) and all(model_hash(a)==report['materials'][m]['state'] for m,a in models.items())
        oracle=qualified(v['oracle']['summary']) and qualified(held['oracle']['summary'])
        learned=qualified(v['neighbors']['summary']) and qualified(s) and localization(v['neighbors']['summary']) and localization(s)
        advantage=s['unknown']>=held['prior']['summary']['unknown']+6 and s['old']>=held['prior']['summary']['old']-2 and s['new']>=held['prior']['summary']['new']-1
        neighbor_advantage=sum(s[k+'_span_exact'] for k in ('old','new','unknown'))>sum(held['inside']['summary'][k+'_span_exact'] for k in ('old','new','unknown'))
        report.update(status='COMPLETED',held=held,source_and_frozen_unchanged=unchanged,
            oracle_representation_gate=oracle,learned_span_gate=learned,address_advantage_gate=advantage,
            neighbor_advantage=neighbor_advantage,bounded_single_entity_address_gate=unchanged and learned and advantage)
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(folder/'report.json',report)

def cold(folder):
    r=json.loads((folder/'report.json').read_text(encoding='utf-8'))
    if r['status']!='COMPLETED' or r['cohort']!=COHORT or sha_file(folder/'preheld.json')!=r['preheld_sha256']:
        raise RuntimeError('cold report')
    model,tok,_=load_source_offline()
    if model_hash(model)!=SOURCE:raise RuntimeError('cold source')
    extensions,unknown=load_frozen(folder,r['hidden_size']);models={}
    for mode,pin in r['materials'].items():
        p=folder/(mode+'.safetensors')
        if sha_file(p)!=pin['file']:raise RuntimeError('cold file')
        a=NativeEntitySpanLocator(r['hidden_size'],width=WIDTH,max_span=SPAN,neighbors=mode=='neighbors')
        a.load_state_dict(load_file(str(p)),strict=True);a.eval().requires_grad_(False)
        if model_hash(a)!=pin['state']:raise RuntimeError('cold state')
        models[mode]=a
    test=capture_rows(model,tok,cohort('held'),extensions['a'])
    held=evaluation(test,extensions['a'],models,r['offsets'])
    exact=held==r['held'] and model_hash(model)==SOURCE and verify_frozen(extensions,unknown)
    dump(folder/'cold.json',dict(cold_exact=exact,held=held,training_steps=0))
    if not exact:raise RuntimeError('cold mismatch')

def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('run','cold'),required=True)
    p.add_argument('--output',type=Path,required=True)
    for name in ('old','growth','unknown'):p.add_argument('--'+name,type=Path)
    a=p.parse_args();torch.set_num_threads(2);torch.manual_seed(SEED)
    if a.phase=='run':
        if any(x is None for x in (a.old,a.growth,a.unknown)):raise RuntimeError('frozen materials required')
        run(a.output,a.old,a.growth,a.unknown)
    else:cold(a.output)
if __name__=='__main__':main()
