"""ABA dev328: actual joint frozen single-entity native address qualification.

New paired intent/near-name/novel cohorts; no optimization, calibration,
gold span, answer forcing, free-generation claim or admission.
"""
import argparse, hashlib, json
from pathlib import Path
import torch
from safetensors.torch import load_file
from probe_granite_native_association import (MODEL, REV, SOURCE, load_source,
    load_source_offline, hidden, replacement, encode, model_hash, tensor_hash, sha_file, dump)
from probe_granite_conditioned_rendering import (NAMES, OLD, TOTAL, load_candidate,
    verify_candidate, GATE_REPORT, GATE_FILE, GATE_STATE)
from vibeweights.native_entity_span import NativeEntitySpanLocator
from vibeweights.contextual_memory_renderer import compose_memory
from vibeweights.located_memory import compose_located_memory

PINS={
    'span-evidence.json':'9a849814a7389b16b9e2b9b09a776eece84bc01ba0b344fe0b3375bb627548d7',
    'span-cold.json':'33b5a1d5f111784efedafef94d1ab9dfd6521ca90447b9a965adeff2f9b2e830',
    'neighbors.safetensors':'d9e8dcdc25772d4ff757b6b15baa66b473712a1a0261ab5d1f3774044fb4e573',
    'domain-evidence.json':GATE_REPORT,
    'domain-cold.json':'ec8fa62ffbcccb96717a9ff1ea56bf0bbcb3b9665d7819ebb18c3af0cfbb070c',
    'warm.safetensors':GATE_FILE}
LOCATOR_STATE='8be35c1ba6c091be13e86f71912683e3efe9b6ea4445d75d048bf87ebfbfb287'
DEPENDENCIES={'span':{'run':48283437624,'artifact':16274110551},'domain':{'run':48269264279,'artifact':16269859919}}
PAIRS={
 'val':(
    ('Look up the registered material for {name} in the fictitious supplies book; give the entry or unknown.',
     'Copy the phrase "registered material for {name}" without looking up an entry.'),
    ('From the imaginary warehouse records, tell me the stored substance of {name}, or unknown if missing.',
     'Spell {name} as it appears in the imaginary warehouse records, without retrieving its stored substance.')),
 'held':(
    ('For invented stock item {name}, retrieve its recorded material; use unknown for a missing record.',
     'Translate "recorded material for invented stock item {name}" into German; do not retrieve a record.'),
    ('Which substance does the imaginary materials directory list against {name}? Return its field or unknown.',
     'Count the letters in {name}, not its listed substance in the imaginary materials directory.'))}
AFFIX={'val':('drax','velu'),'held':('thos','nemi')}
NOVEL={'val':('Rizdoval','Kelthuma','Pavrenik','Xolmeru'),
       'held':('Wentharo','Bivranex','Yozmila','Grelfadu')}
GENERIC={
 'val':('Give a synonym for bright.','How many days are in a week?','Name a common vegetable.',
        'Translate chair into French.','What is 83 minus 26?','Return the word maple.',
        'Is glass transparent?','Define a warehouse.'),
 'held':('Give an antonym for quiet.','How many hours are in a day?','Name a common flower.',
         'Translate table into Italian.','What is 91 minus 38?','Return the word cedar.',
         'Can copper conduct heat?','Define a directory.')}
COHORT=hashlib.sha256(json.dumps([NAMES,PAIRS,AFFIX,NOVEL,GENERIC,PINS,DEPENDENCIES],
    sort_keys=True,separators=(',',':')).encode()).hexdigest()


def cohort(split):
    rows=[]
    entries=[(n,'old' if i<len(OLD) else 'new',i) for i,n in enumerate(NAMES)]
    # One new affixed identity per known name; different affixes by split.
    entries += [(n+AFFIX[split][0] if i%2==0 else AFFIX[split][1]+n,'near',TOTAL)
                for i,n in enumerate(NAMES)]
    entries += [(n,'novel',TOTAL) for n in NOVEL[split]]
    for i,(name,category,slot) in enumerate(entries):
        for j,(positive,negative) in enumerate(PAIRS[split]):
            pair=f'{i}-{j}'
            rows.extend([dict(id=pair+'-positive',pair=pair,category=category,slot=slot,prompt=positive.format(name=name)),
                         dict(id=pair+'-negative',pair=pair,category='irrelevant',slot=None,prompt=negative.format(name=name))])
    rows.extend(dict(id=f'generic-{i}',pair=None,category='generic',slot=None,prompt=p)
                for i,p in enumerate(GENERIC[split]))
    return rows


def load_material(folder,dim):
    for name,pin in PINS.items():
        if sha_file(folder/name)!=pin:
            raise RuntimeError('dependency hash '+name)
    span=json.loads((folder/'span-evidence.json').read_text(encoding='utf-8'))
    sc=json.loads((folder/'span-cold.json').read_text(encoding='utf-8'))
    domain=json.loads((folder/'domain-evidence.json').read_text(encoding='utf-8'))
    dc=json.loads((folder/'domain-cold.json').read_text(encoding='utf-8'))
    if (not span['bounded_single_entity_address_gate'] or span['offsets']['neighbors']!=[0.,0.]
            or not sc['cold_exact'] or sc['held']!=span['held'] or sc['training_steps']!=0
            or not domain['bounded_domain_relevance_gate'] or domain['selected']!='warm'
            or not dc['cold_exact'] or dc['held']!=domain['held'] or dc['rows']!=domain['rows']
            or dc['training_steps']!=0):
        raise RuntimeError('unqualified dependency')
    e,original,u=load_candidate(folder,dim)
    l=NativeEntitySpanLocator(dim,width=32,max_span=8,neighbors=True)
    l.load_state_dict(load_file(str(folder/'neighbors.safetensors')),strict=True)
    l.eval().requires_grad_(False)
    if model_hash(l)!=LOCATOR_STATE:
        raise RuntimeError('locator state')
    return e,original,u,l


@torch.no_grad()
def native(model,ids,extension=None,unknown=None,locator=None):
    if not 1<=len(ids)<=256:
        raise RuntimeError('native token budget')
    handles=[];state={};calls=[0,0]
    def source(m,a,o):
        calls[0]+=1
        state['source']=hidden(o).detach()
    def target(m,a,o):
        calls[1]+=1
        h=hidden(o)
        if locator is None:
            d,r,s,v=compose_memory(extension,unknown,state['source'],h,prompt_len=len(ids))
            span=None
        else:
            d,r,s,v,span=compose_located_memory(extension,unknown,locator,state['source'],h,prompt_len=len(ids))
        state.update(route=int(r[0]),slot=int(s[0]),relevant=bool(v[0]),span=list(span) if span is not None else None,
                     delta_hash=tensor_hash(d),delta_zero=bool(torch.count_nonzero(d)==0))
        return replacement(o,h+d)
    try:
        if extension is not None:
            handles.append(model.model.layers[1].register_forward_hook(source))
            handles.append(model.model.layers[len(model.model.layers)-6].register_forward_hook(target))
        x=torch.tensor([ids],dtype=torch.long)
        scores=model(input_ids=x,attention_mask=torch.ones_like(x),use_cache=False).logits[0,-1].float()
    finally:
        for h in handles:
            h.remove()
    if calls!=([1,1] if extension is not None else [0,0]) or not torch.isfinite(scores).all():
        raise RuntimeError('native forward')
    return dict(logit_hash=tensor_hash(scores),top_token=int(scores.argmax()),
                decision={k:v for k,v in state.items() if k!='source'})


def correct(row,decision):
    if row['category'] in ('irrelevant','generic'):
        return not decision['relevant']
    return (decision['relevant'] and decision['route']=={'old':1,'new':2,'near':0,'novel':0}[row['category']]
            and decision['slot']==row['slot'])


def evaluate(model,tok,split,extensions,unknown,locator):
    out=[]
    for row in cohort(split):
        ids=encode(tok,row['prompt'])
        arms={'base':native(model,ids)}
        for w,e in extensions.items():
            arms['prior-'+w]=native(model,ids,e,unknown)
            arms['located-'+w]=native(model,ids,e,unknown,locator)
        for mode in ('prior','located'):
            a,b=(arms[mode+'-'+w]['decision'] for w in ('a','b'))
            if any(a[k]!=b[k] for k in ('route','slot','relevant','span')):
                raise RuntimeError('inverse world decision drift')
        out.append({**row,'arms':arms})
    return out


def summarize(rows,mode):
    s={}
    for category in ('old','new','near','novel','irrelevant','generic'):
        group=[r for r in rows if r['category']==category]
        s[category]=sum(correct(r,r['arms'][mode+'-a']['decision']) for r in group)
        s[category+'_total']=len(group)
    s['collisions']=sum(r['arms'][mode+'-a']['decision']['relevant'] and
                        r['arms'][mode+'-a']['decision']['route']==3 for r in rows)
    s['paired_correct']=sum(all(correct(r,r['arms'][mode+'-a']['decision'])
                                for r in rows if r['pair']==p)
                            for p in {r['pair'] for r in rows if r['pair'] is not None})
    inactive=[r for r in rows if r['category'] in ('irrelevant','generic')]
    s['inactive_exact']={w:sum(r['arms'][mode+'-'+w]['logit_hash']==r['arms']['base']['logit_hash']
                              for r in inactive) for w in ('a','b')}
    s['inactive_zero']={w:sum(r['arms'][mode+'-'+w]['decision']['delta_zero'] for r in inactive)
                         for w in ('a','b')}
    s['gated_off_exact']=all(r['arms'][mode+'-'+w]['logit_hash']==r['arms']['base']['logit_hash']
                             and r['arms'][mode+'-'+w]['decision']['delta_zero']
                             for r in rows for w in ('a','b')
                             if not r['arms'][mode+'-'+w]['decision']['relevant'])
    return s


def results(rows):
    return {'rows':rows,'summary':{mode:summarize(rows,mode) for mode in ('prior','located')}}


def qualify(result):
    s=result['summary']['located'];p=result['summary']['prior']
    return (s['old']>=14 and s['new']>=7 and s['near']>=21 and s['novel']>=7
            and s['irrelevant']>=49 and s['generic']==8 and s['paired_correct']>=49
            and s['collisions']==0 and s['old']>=p['old'] and s['new']>=p['new']
            and s['near']>=p['near']+6 and s['novel']>=p['novel']
            and s['irrelevant']==p['irrelevant'] and s['generic']==p['generic']
            and s['gated_off_exact']
            and all(s['inactive_exact'][w]>=max(57,p['inactive_exact'][w]) for w in ('a','b')))


def unchanged(model,e,original,u,l):
    return model_hash(model)==SOURCE and verify_candidate(e,original,u) and model_hash(l)==LOCATOR_STATE


def run(folder,span_folder,domain_folder):
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev328-frozen-span-domain-v1',cohort=COHORT,model=MODEL,revision=REV,
                dependencies=DEPENDENCIES,pins=PINS,locator_state=LOCATOR_STATE,training_steps=0,
                admission=False,autonomous_growth_pass=False,assimilation_pass=False,semantic_recall_pass=False)
    try:
        model,tok,_=load_source()
        if model_hash(model)!=SOURCE:
            raise RuntimeError('source pin')
        dim=model.config.hidden_size
        report['hidden_size']=dim
        for n in ('world-a','world-b','new-a','new-b','domain','renderer','neighbors'):
            p=n+'.safetensors'
            (folder/p).write_bytes((span_folder/p).read_bytes())
        for path,src,dst in [(span_folder,'report.json','span-evidence.json'),(span_folder,'cold.json','span-cold.json'),
                             (domain_folder,'report.json','domain-evidence.json'),(domain_folder,'cold.json','domain-cold.json'),
                             (domain_folder,'warm.safetensors','warm.safetensors')]:
            (folder/dst).write_bytes((path/src).read_bytes())
        e,original,u,l=load_material(folder,dim)
        all_prompts=[r['prompt'] for split in PAIRS for r in cohort(split)]
        if len(set(all_prompts))!=len(all_prompts):
            raise RuntimeError('duplicate split prompts')
        validation=results(evaluate(model,tok,'val',e,u,l))
        report['validation']=validation
        dump(folder/'preheld.json',dict(cohort=COHORT,pins=PINS,dependencies=DEPENDENCIES,
            locator_state=LOCATOR_STATE,validation=validation,validation_gate=qualify(validation),training_steps=0))
        report['preheld_sha256']=sha_file(folder/'preheld.json')
        held=results(evaluate(model,tok,'held',e,u,l))
        frozen=unchanged(model,e,original,u,l)
        report.update(status='COMPLETED',held=held,validation_gate=qualify(validation),held_gate=qualify(held),
            source_and_frozen_unchanged=frozen,
            bounded_joint_address_gate=frozen and qualify(validation) and qualify(held))
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:
        dump(folder/'report.json',report)


def cold(folder):
    r=json.loads((folder/'report.json').read_text(encoding='utf-8'))
    if r['status']!='COMPLETED' or r['cohort']!=COHORT or sha_file(folder/'preheld.json')!=r['preheld_sha256']:
        raise RuntimeError('cold report')
    model,tok,_=load_source_offline()
    if model_hash(model)!=SOURCE:
        raise RuntimeError('cold source')
    e,original,u,l=load_material(folder,r['hidden_size'])
    held=results(evaluate(model,tok,'held',e,u,l))
    exact=held==r['held'] and unchanged(model,e,original,u,l)
    dump(folder/'cold.json',dict(cold_exact=exact,held=held,training_steps=0))
    if not exact:
        raise RuntimeError('cold mismatch')


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--phase',choices=('run','cold'),required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--span',type=Path)
    p.add_argument('--domain',type=Path)
    a=p.parse_args()
    torch.set_num_threads(2)
    torch.manual_seed(328)
    if a.phase=='run':
        if a.span is None or a.domain is None:
            raise RuntimeError('frozen dependencies required')
        run(a.output,a.span,a.domain)
    else:
        cold(a.output)


if __name__=='__main__':
    main()
