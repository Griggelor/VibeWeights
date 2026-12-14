"""Fresh paired counterbalanced native depth experiment after dev569.
Freeze original cores; compare ordinary and explicitly deeper learning exposure.
Only verified adjacent transitions train heads; full-vocabulary margin diagnostic.
"""
import argparse,json
from pathlib import Path
import torch
from vibeweights.dialogue_learning import pin,require
from vibeweights.latent_local_depth import LatentDepthHead,core_pin
from probe_native_latent_depth import (prepare as prepare_material,cores,prepare_state,
    SOURCE,sha,load_source,load_source_offline,model_hash,target_ids,dump,
    snapshot,restore_heads,fixed_cores,TRAIN,HELD,NEUTRAL_TRAIN,NEUTRAL_HELD,
    PRACTICE as P555,HOLDOUT as H555,P_NEUTRAL as PN555,H_NEUTRAL as HN555,RULES)
from probe_native_latent_group_depth import (PRACTICE as P567,HELD_NEW as H567,PN as PN567,HN as HN567)
from probe_granite_adaptive_latent import head as native_head,tensor_hash

CONTRACT='dev571-native-counterbalanced-depth-v1'
PRACTICE=(('squirrel','piano'),('jaguar','accordion'),('raven','saxophone'),
          ('Zebra','Taschenrechner'),('Delfin','Gießkanne'),('Efeu','Schlauch'))
HELD_NEW=(('lobster','headphones'),('rhino','thermometer'),('crocus','tripod'),
          ('Kranich','Pinsel'),('Seehund','Wärmflasche'),('Kastanie','Kugelschreiber'))
PN=('What is 3 times 4?','Return only the letter H.','Welche Farbe hat die Nacht?','Nenne das Gegenteil von nass.')
HN=('Return only the letter V.','What is 15 minus 8?','Welche Farbe hat eine reife Tomate?','Was ist das Gegenteil von weich?')
POLICIES=('ordinary','exploration')
ARMS=('baseline','fixed1','fixed2','fixed3',*POLICIES)
MAX_DEPTH=3

def cohort():
    old={w.casefold() for p in (*TRAIN,*HELD,*P555,*H555,*P567,*H567) for w in p}
    new=[w.casefold() for p in (*PRACTICE,*HELD_NEW) for w in p]
    require(not old&set(new) and len(new)==len(set(new)),'fresh disjoint concepts')
    require(not set((*NEUTRAL_TRAIN,*NEUTRAL_HELD,*PN555,*HN555,*PN567,*HN567))&set((*PN,*HN)),
        'fresh neutral prompts')
    out={}
    for split,pairs,neutral in [('practice',PRACTICE,PN),('held',HELD_NEW,HN)]:
        rows=[]
        for i,(living,artifact) in enumerate(pairs):
            for swap in (False,True):
                a,b=(artifact,living) if swap else (living,artifact)
                for rule in RULES:
                    # Identical A/B order across opposing rules; both orders
                    # represented for every pair, in both languages.
                    label='B' if (rule=='TAVIK')==swap else 'A'
                    if i<3:
                        prompt=(f'Apply {rule} to A: {a}; B: {b}. Reply with A or B.'
                            if split=='practice' else f'Which entry fits {rule}? A is {a}, B is {b}. Give one letter.')
                    else:
                        prompt=(f'Nutze {rule}: A ist {a}; B ist {b}. Antworte mit A oder B.'
                            if split=='practice' else f'Welcher Eintrag entspricht {rule}? A ({a}), B ({b}). Nenne nur A oder B.')
                    rows.append(dict(id=f'{split}-{i}-{int(swap)}-{rule}',prompt=prompt,
                        pair=i,swap=swap,options=[a,b],rule=rule,label=label))
        rows.extend(dict(id=split+'-neutral-'+str(i),prompt=q,rule=None,label=None,pair=None,swap=None,options=None)
                    for i,q in enumerate(neutral))
        require(len(rows)==28,'fixed counterbalanced cohort')
        for i in range(len(pairs)):
            subset=[q for q in rows if q['pair']==i]
            require(len(subset)==4 and all(sum(q['label']==v for q in subset if q['rule']==k)==1
                for v in ('A','B') for k in RULES),'counterbalanced rule and position')
            for swap in (False,True):
                a,b=[q for q in subset if q['swap']==swap]
                require(a['options']==b['options'] and a['label']!=b['label'],'opposite rules same options')
        out[split]=rows
    require(len({x['prompt'] for v in out.values() for x in v})==56,'distinct prospective prompts')
    return out

def setup():
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(571)

def prepare(archive,output):
    output.mkdir(parents=True,exist_ok=False)
    prepare_material(archive,output/'material')
    dump(output/'report.json',dict(contract=CONTRACT,status='READY',cohort=cohort(),
        cohort_sha256=pin(cohort()),material_report_sha256=sha((output/'material'/'report.json').read_bytes()),
        source_sha256=SOURCE,practice=[],held=[],admission=False))

def open_material(output,r):
    require(sha((output/'material'/'report.json').read_bytes())==r['material_report_sha256'],'exact material report')
    return cores(output/'material')

@torch.inference_mode()
def score(model,tok,value,wanted):
    logits=native_head(model,value)[0];token=int(logits.argmax())
    other=logits.detach().clone();other[wanted]=-torch.inf
    margin=float(logits[wanted].double()-other.max().double())
    return dict(token=token,text=tok.decode([token]),verified=token==wanted,
        wanted_vs_best_other_logit_margin=margin,logits_sha256=tensor_hash(logits))

def state(heads):return {k:snapshot(v) for k,v in sorted(heads.items())}

def episode(model,tok,es,heads,fixed,row,labels,learn):
    ref,wanted,info=prepare_state(model,tok,row,labels)
    src,tgt=ref['source'],ref['target'];out={}
    baseline=score(model,tok,tgt,wanted)
    for k,e in sorted(es.items()):
        arms={}
        for policy in POLICIES:
            observations=[]
            def oracle(candidate):
                v=score(model,tok,candidate,wanted);observations.append(v)
                return v['verified'],float(v['verified'])
            d,receipt=e.adaptive_residual(src,tgt,heads[policy][k],max_steps=MAX_DEPTH,
                diagnostic=learn,learn=learn,oracle=oracle if learn else None,
                explore_steps=MAX_DEPTH if learn and policy=='exploration' else 1)
            arms[policy]=dict(readout=score(model,tok,tgt+d,wanted),receipt=receipt,
                work=receipt['total_recurrent_steps'],observations=observations)
            if learn and policy=='exploration':
                require(receipt['actual_recurrent_steps']==MAX_DEPTH and receipt['diagnostic_shadow_steps']==0,
                    'exact deeper practice exposure')
        if not learn:
            arms['baseline']=dict(readout=baseline,work=0,receipt=None,observations=[])
            for i in range(1,MAX_DEPTH+1):
                with torch.inference_mode():d=fixed[k][i].residual(src,tgt)
                arms['fixed'+str(i)]=dict(readout=score(model,tok,tgt+d,wanted),work=i,receipt=None,observations=[])
            for policy in POLICIES:
                a=arms[policy];d=a['receipt']
                require(a['readout']==arms['fixed'+str(d['actual_recurrent_steps'])]['readout']
                    and d['update'] is None and d['diagnostic_shadow_steps']==0 and 'exploration' not in d,
                    'frozen held policy and same-depth parity')
        out[k]=arms
    return dict(id=row['id'],native=info,owners=out)

def totals(rows):
    tasks=cohort()['held'];result={}
    for owner in RULES:
        result[owner]={}
        for arm in ARMS:
            records=[x['owners'][owner][arm] for x in rows]
            by_kind={}
            for kind in (*RULES,'neutral'):
                v=[a for a,q in zip(records,tasks,strict=True) if (q['rule'] or 'neutral')==kind]
                by_kind[kind]=dict(cases=len(v),verified=sum(x['readout']['verified'] for x in v),
                    recurrent_steps=sum(x['work'] for x in v))
            pairs=sum(all(a['readout']['verified'] for a,q in zip(records,tasks,strict=True) if q['pair']==i)
                for i in range(len(HELD_NEW)))
            result[owner][arm]=dict(by_kind=by_kind,all_four_rule_position_cases_correct=pairs,
                pair_count=len(HELD_NEW))
    return result

def practice_totals(rows):
    return {p:{k:dict(recurrent_steps=sum(a['work'] for a in v),
        qualified_transitions=sum(e['target'] is not None for a in v for e in a['receipt']['evidence']),
        updates=sum(a['receipt']['update'] is not None for a in v),
        forced_continuations=sum(a['receipt'].get('exploration',{}).get('forced_continuations',0) for a in v))
        for k in RULES for v in [[x['owners'][k][p] for x in rows]]} for p in POLICIES}

def run(output):
    setup();r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['status']=='READY' and r['cohort']==cohort() and r['cohort_sha256']==pin(cohort()),
        'exact prospective cohort')
    model,tok,_=load_source_offline();require(model_hash(model)==SOURCE,'exact frozen native decoder')
    es=open_material(output,r);labels=target_ids(tok);fixed=fixed_cores(es)
    heads={p:{k:LatentDepthHead(e) for k,e in es.items()} for p in POLICIES}
    start={k:core_pin(e) for k,e in es.items()};r['initial_heads']=state(heads)
    for row in cohort()['practice']:
        r['practice'].append(episode(model,tok,es,heads,fixed,row,labels,True))
        dump(output/'report.json',r)
    r['heads_before_held']=state(heads);r['practice_totals']=practice_totals(r['practice'])
    for row in cohort()['held']:
        r['held'].append(episode(model,tok,es,heads,fixed,row,labels,False))
        dump(output/'report.json',r)
    require(state(heads)==r['heads_before_held'] and model_hash(model)==SOURCE and
        start=={k:core_pin(e) for k,e in es.items()},'exact frozen material')
    r.update(status='COMPLETED',totals=totals(r['held']),native_full_prompt_forwards=56,
        native_generation_calls=0,native_core_training_steps=0,held_heads_frozen=True,
        margin_used_for_learning=False,matched_total_practice_compute_claim=False,
        semantic_generalization_proven=False,admission=False)
    dump(output/'report.json',r)

def cold(output):
    setup();r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['status']=='COMPLETED' and r['cohort']==cohort(),'completed exact original run')
    model,tok,_=load_source_offline();require(model_hash(model)==SOURCE,'exact cold native decoder')
    es=open_material(output,r);labels=target_ids(tok);fixed=fixed_cores(es)
    heads={p:restore_heads(es,r['heads_before_held'][p]) for p in POLICIES}
    held=[episode(model,tok,es,heads,fixed,row,labels,False) for row in cohort()['held']]
    require(held==r['held'] and state(heads)==r['heads_before_held'] and model_hash(model)==SOURCE,
        'exact cold native counterbalanced readouts')
    dump(output/'cold.json',dict(contract=CONTRACT,cold_exact=True,report_sha256=sha((output/'report.json').read_bytes()),
        native_full_prompt_forwards=28,training_steps=0,admission=False))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('prepare','download-model','run','cold'))
    p.add_argument('--archive',type=Path);p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='prepare':prepare(a.archive,a.output)
    elif a.phase=='download-model':setup();load_source()
    elif a.phase=='run':run(a.output)
    else:cold(a.output)
