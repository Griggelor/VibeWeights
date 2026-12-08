"""ABA A3n: independent correction of known-value rendering.

Reuse exact dev316 learned addresses and values; only a new additive
correction is optimized. Both inverse worlds, matched CE and CE plus
first-token competition against wrong material and unknown. Fresh
practice/validation/held wording; no old held prompts or answer forcing.
"""
import argparse,hashlib,json,random
from pathlib import Path
import torch
from torch.nn import functional as F
from safetensors.torch import save_file,load_file
from probe_granite_native_association import (MODEL,REV,SOURCE,load_source,load_source_offline,
    capture,native,generate,encode,eos_id,model_hash,sha_file,dump)
from probe_granite_counterfactual_knowledge import answer_ids
from probe_granite_contrastive_span import NAMES,BITS,WORDS
from probe_granite_unknown_rendering import PRIOR_PINS,load_priors
from vibeweights.native_value_correction import NativeValueCorrection,first_token_competition

SEED=321;STEPS=64;MARGIN=1.;WEIGHT=.5;SLOTS=len(NAMES)
TEMPLATES={
 'train':('State the material assigned to {name} in the made-up register. If the record is missing say unknown. Just the word.',
          'A fictional database stores substances for objects. What substance is stored for {name}? Answer only copper, glass or unknown.',
          'For the invented stock record of {name}, report the recorded material without explanation.',
          'Give one word for the material field of fictional object {name}, or unknown when there is no entry.'),
 'val':('Which material is registered under the name {name} in this imaginary database? If no record, reply unknown.',
        'Report the entry for {name} from the invented substance register. Only the material or unknown.'),
 'held':('Read out the substance assigned to {name} by the fictional record system. If it has no record, say unknown.',
         'For the imaginary stock entry named {name}, state its material in one word.',
         'Which registered substance belongs to {name} in the made-up inventory? Answer copper, glass or unknown when not listed.')}
UNKNOWN={'val':('Fendarex','Korvexo','Mavilot','Veskadin'),
         'held':('Fendarii','Korvexum','Pelvorix','Tavrekon')}
NEUTRAL={'val':('Return the word meadow.','What is 31 minus 12?','Translate apple into German.','Name a common insect.'),
         'held':('Return only the word orchard.','What is 29 minus 11?','Translate river into French.','Name a common gemstone.',
                 'Repeat Fendari without explanation.','Spell Korvex.','Is copper a metal?','What is a stock register?')}
ARMS=tuple(f'{mode}-{w}' for mode in ('ce','contrast') for w in ('a','b'))
COHORT=hashlib.sha256(json.dumps([NAMES,BITS,TEMPLATES,UNKNOWN,NEUTRAL,MARGIN,WEIGHT],
    ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

def cohort(split):
    rows=[]
    for i,name in enumerate(NAMES):
        for j,t in enumerate(TEMPLATES[split]):
            rows.append(dict(id=f'known-{i}-{j}',prompt=t.format(name=name),slot=i,known=True,
                labels={'a':WORDS[BITS[i]],'b':WORDS[1-BITS[i]]}))
    if split!='train':
        for i,name in enumerate(UNKNOWN[split]):
            for j,t in enumerate(TEMPLATES[split][:2]):
                rows.append(dict(id=f'unknown-{i}-{j}',prompt=t.format(name=name),slot=SLOTS,known=False,labels=None))
        rows.extend(dict(id=f'neutral-{i}',prompt=p,slot=None,known=None,labels=None) for i,p in enumerate(NEUTRAL[split]))
    return rows

@torch.no_grad()
def addresses(model,tok,prior,rows):
    result=[]
    for r in rows:
        s=capture(model,encode(tok,r['prompt']),1)
        p=prior.scores(s).softmax(-1)[0]
        result.append(dict(id=r['id'],known=r['known'],slot=r['slot'],predicted=int(p.argmax()),posterior=p.tolist()))
    return result

def address_summary(rows):
    out={}
    for name,k in (('known',True),('unknown',False),('neutral',None)):
        a=[r for r in rows if r['known'] is k]
        out[name+'_total']=len(a)
        out[name+'_correct']=sum(r['predicted']==(SLOTS if k is None else r['slot']) for r in a)
    return out

def fit(model,tok,prior,rows,arm):
    mode,w=arm.split('-');a=NativeValueCorrection(prior)
    initial=model_hash(a);opt=torch.optim.AdamW([a.correction],lr=.015,weight_decay=.001)
    eos,_=eos_id(model);rng=random.Random(SEED);losses=[]
    answer={word:answer_ids(tok,word) for word in (*WORDS,'unknown')}
    if len({v[0] for v in answer.values()})!=3:raise RuntimeError('distinct first-token competition required')
    data=[(encode(tok,r['prompt']),r['slot'],r['labels'][w]) for r in rows]
    order=list(range(len(data)));rng.shuffle(order)
    for step in range(STEPS):
        if step and step%len(order)==0:rng.shuffle(order)
        ids,slot,word=data[order[step%len(order)]];ans=answer[word]
        opt.zero_grad(set_to_none=True)
        s,p=native(model,ids+ans,adapter=a,source_layer=1,prompt_len=len(ids),grad=True)
        if int(p[0].argmax())!=slot:raise RuntimeError('practice address drift')
        logits=s[len(ids)-1:];labels=torch.tensor(ans+[eos],dtype=torch.long)
        if logits.shape[0]!=labels.numel():raise RuntimeError('answer binding')
        ce=F.cross_entropy(logits,labels)
        aux=first_token_competition(logits[0],ans[0],tuple(v[0] for k,v in answer.items() if k!=word),margin=MARGIN)
        loss=ce+(WEIGHT*aux if mode=='contrast' else 0.)
        if not torch.isfinite(loss):raise RuntimeError('loss nonfinite')
        loss.backward()
        if any(p.grad is not None for p in model.parameters()) or any(p.grad is not None for p in prior.parameters()):
            raise RuntimeError('frozen gradient leak')
        if a.correction.grad is None or not torch.isfinite(a.correction.grad).all():raise RuntimeError('correction gradient')
        torch.nn.utils.clip_grad_norm_([a.correction],1.);opt.step()
        if step%8==0 or step==STEPS-1:losses.append(dict(step=step,ce=float(ce.detach()),competition=float(aux.detach())))
    a.eval().requires_grad_(False)
    return a,dict(steps=STEPS,before=initial,after=model_hash(a),losses=losses,
        trainable_parameters=a.correction.numel(),answer_tokens=answer)

def evaluate(model,tok,priors,adapters):
    result=[]
    for r in cohort('held'):
        row={**r,'arms':{'base':generate(model,tok,r,None,1)}}
        for w,a in priors.items():row['arms']['prior-'+w]=generate(model,tok,r,a,1)
        for arm,a in adapters.items():row['arms'][arm]=generate(model,tok,r,a,1)
        if adapters:row['arms']['shuffle-a']=generate(model,tok,r,adapters['contrast-a'],1,True)
        result.append(row)
    return result

def summarize(rows):
    known=[r for r in rows if r['known'] is True];unknown=[r for r in rows if r['known'] is False]
    neutral=[r for r in rows if r['known'] is None];out={}
    for arm in rows[0]['arms']:
        w='b' if arm.endswith('-b') else 'a'
        def correct(r):return r['arms'][arm]['parsed']==r['labels'][w]
        out[arm]=dict(correct=sum(map(correct,known)),
            copper_correct=sum(correct(r) for r in known if r['labels'][w]=='copper'),
            glass_correct=sum(correct(r) for r in known if r['labels'][w]=='glass'),
            all_three=sum(all(correct(r) for r in known[i:i+3]) for i in range(0,len(known),3)),
            unknown_rendered=sum(r['arms'][arm]['parsed']=='unknown' for r in unknown),
            unknown_logit_exact=sum(r['arms'][arm]['logit_hashes']==r['arms']['base']['logit_hashes'] for r in unknown),
            neutral_logit_exact=sum(r['arms'][arm]['logit_hashes']==r['arms']['base']['logit_hashes'] for r in neutral))
        if arm.startswith(('ce-','contrast-')):
            out[arm]['address_parity']=sum(r['arms'][arm]['predicted']==r['arms']['prior-'+w]['predicted'] for r in rows)
    flips={mode:sum(r['arms'][mode+'-a']['parsed']==r['labels']['a'] and r['arms'][mode+'-b']['parsed']==r['labels']['b']
                    for r in known) for mode in ('prior','ce','contrast') if mode+'-a' in out}
    return out,flips

def run(folder,prior_folder):
    folder.mkdir(parents=True,exist_ok=False)
    report=dict(contract='dev321-frozen-value-correction-v1',cohort=COHORT,model=MODEL,revision=REV,
        prior_pins={k:list(v) for k,v in PRIOR_PINS.items()},materials={},training={},
        admission=False,autonomous_growth_pass=False,assimilation_pass=False,general_semantic_gain_pass=False)
    try:
        model,tok,_=load_source();start=model_hash(model);dim=model.config.hidden_size
        if start!=SOURCE:raise RuntimeError('source pin')
        report.update(source_state_before=start,hidden_size=dim,
            held_input_lengths=[len(encode(tok,r['prompt'])) for r in cohort('held')])
        priors=load_priors(prior_folder,dim)
        for w in priors:
            (folder/('world-'+w+'.safetensors')).write_bytes((prior_folder/('world-'+w+'.safetensors')).read_bytes())
        train=cohort('train');ta=addresses(model,tok,priors['a'],train)
        vr=addresses(model,tok,priors['a'],cohort('val'));vs=address_summary(vr)
        eligible=[r for r,a in zip(train,ta) if a['predicted']==r['slot']]
        counts=[sum(r['slot']==i for r in eligible) for i in range(SLOTS)]
        ready=(vs['known_correct']>=12 and vs['unknown_correct']>=6 and vs['neutral_correct']>=3
            and min(counts)>=3)
        report.update(address_practice=ta,eligible_per_slot=counts,address_validation=dict(rows=vr,summary=vs,qualified=ready))
        adapters={}
        if ready:
            for arm in ARMS:
                a,rec=fit(model,tok,priors[arm[-1]],eligible,arm);adapters[arm]=a
                p=folder/(arm+'.safetensors')
                # Persist only the additive correction. Parent exact artifact separate.
                save_file({'correction':a.correction.detach()},str(p))
                report['materials'][arm]=dict(file=sha_file(p),state=model_hash(a));report['training'][arm]=rec
        dump(folder/'preheld.json',dict(cohort=COHORT,prior_pins=report['prior_pins'],materials=report['materials'],
            training=report['training'],address_validation=report['address_validation'],eligible_per_slot=counts))
        report['preheld_sha256']=sha_file(folder/'preheld.json')
        ha=addresses(model,tok,priors['a'],cohort('held'));hs=address_summary(ha)
        rows=evaluate(model,tok,priors,adapters);s,flips=summarize(rows)
        unchanged=model_hash(model)==start and all(model_hash(a)==PRIOR_PINS[w][1] for w,a in priors.items()) and all(
            model_hash(a)==report['materials'][arm]['state'] for arm,a in adapters.items())
        address_gate=ready and hs['known_correct']>=20 and hs['unknown_correct']>=6 and hs['neutral_correct']>=6
        known=ready and all(s['contrast-'+w]['correct']>=max(20,s['prior-'+w]['correct'])
            and s['contrast-'+w]['all_three']>=6 and s['contrast-'+w]['copper_correct']>=10
            and s['contrast-'+w]['glass_correct']>=10 for w in priors) and flips['contrast']>=16
        preference=ready and sum(s['contrast-'+w]['correct'] for w in priors)>=sum(s['ce-'+w]['correct'] for w in priors)+2
        retention=ready and all(s['contrast-'+w]['unknown_logit_exact']>=s['prior-'+w]['unknown_logit_exact']
            and s['contrast-'+w]['neutral_logit_exact']>=s['prior-'+w]['neutral_logit_exact']
            and s['contrast-'+w]['address_parity']==len(rows) for w in priors)
        causal=ready and s['contrast-a']['correct']>=s['shuffle-a']['correct']+4
        report.update(status='COMPLETED',held_address=dict(rows=ha,summary=hs),rows=rows,summary=s,flips=flips,
            source_and_priors_unchanged=unchanged,address_gate=address_gate,known_render_gate=known,
            contrastive_advantage_gate=preference,retention_gate=retention,shuffle_gate=causal,
            bounded_known_rendering_gate=unchanged and address_gate and known and preference and retention and causal)
    except Exception as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc));raise
    finally:dump(folder/'report.json',report)

def cold(folder):
    r=json.loads((folder/'report.json').read_text(encoding='utf-8'))
    if r['status']!='COMPLETED' or r['cohort']!=COHORT or sha_file(folder/'preheld.json')!=r['preheld_sha256']:
        raise RuntimeError('cold report')
    model,tok,_=load_source_offline()
    if model_hash(model)!=SOURCE:raise RuntimeError('cold source')
    priors=load_priors(folder,r['hidden_size']);adapters={}
    for arm,pin in r['materials'].items():
        p=folder/(arm+'.safetensors')
        if sha_file(p)!=pin['file']:raise RuntimeError('cold file')
        a=NativeValueCorrection(priors[arm[-1]])
        values=load_file(str(p))
        if set(values)!={'correction'} or values['correction'].shape!=a.correction.shape or values['correction'].dtype!=torch.float32:
            raise RuntimeError('cold correction ABI')
        with torch.no_grad():a.correction.copy_(values['correction'])
        a.eval().requires_grad_(False)
        if model_hash(a)!=pin['state']:raise RuntimeError('cold state')
        adapters[arm]=a
    ha=addresses(model,tok,priors['a'],cohort('held'));rows=evaluate(model,tok,priors,adapters)
    exact=(rows==r['rows'] and dict(rows=ha,summary=address_summary(ha))==r['held_address'] and model_hash(model)==SOURCE
        and all(model_hash(a)==PRIOR_PINS[w][1] for w,a in priors.items()))
    dump(folder/'cold.json',dict(cold_exact=exact,rows=rows,held_address=dict(rows=ha,summary=address_summary(ha)),training_steps=0))
    if not exact:raise RuntimeError('cold mismatch')

def main():
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('run','cold'),required=True)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--prior',type=Path)
    a=p.parse_args();torch.set_num_threads(2);torch.manual_seed(SEED)
    if a.phase=='run':
        if a.prior is None:raise RuntimeError('prior required')
        run(a.output,a.prior)
    else:cold(a.output)
if __name__=='__main__':main()
