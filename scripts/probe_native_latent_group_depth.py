"""Frozen native Granite states, adaptive aligned group continuation.
Prospective separate cohort, original rejected dev298 cores, only group
continuation heads learn. Full native vocabulary readouts, not free text.
"""
import argparse,json
from pathlib import Path
import torch
from vibeweights.dialogue_learning import pin,require
from vibeweights.adaptive_latent import collect_latent
from vibeweights.latent_local_depth import LatentDepthHead,core_pin
from vibeweights.latent_group_depth import GroupDepthHead
from vibeweights.latent_group_recurrence import recurrent_collect_latent
from vibeweights.latent_depth_material import save,load,snapshot
from probe_native_latent_depth import (prepare as prepare_material,cores,prepare_state,score,
    SOURCE,sha,load_source,load_source_offline,model_hash,target_ids,dump,
    TRAIN,HELD,NEUTRAL_TRAIN,NEUTRAL_HELD,PRACTICE as PRIOR_P,HOLDOUT as PRIOR_H,
    P_NEUTRAL as PRIOR_PN,H_NEUTRAL as PRIOR_HN,RULES,CAP)

CONTRACT='dev567-native-latent-group-depth-v1'
PRACTICE=(('kangaroo','microphone'),('leopard','drill'),('peacock','parachute'),
          ('Esel','Zahnbürste'),('Mohn','Schneebesen'),('Krokodil','Briefmarke'))
HELD_NEW=(('camel','violin'),('orchid','helmet'),('octopus','telescope'),
          ('Luchs','Kühlschrank'),('Flamingo','Bügeleisen'),('Lavendel','Rolltreppe'))
PN=('What is 7 plus 6?','Return the letter M.','Welche Farbe hat eine Zitrone?','Nenne das Gegenteil von schwer.')
HN=('Return only the letter Z.','What is 12 minus 7?','Welche Farbe hat eine Orange?','Was ist das Gegenteil von langsam?')
ARMS=('baseline','original','fixed1','fixed2','fixed3','adaptive')
MAX_ROUNDS=3

def cohort():
    old={w.casefold() for p in (*TRAIN,*HELD,*PRIOR_P,*PRIOR_H) for w in p}
    new=[w.casefold() for p in (*PRACTICE,*HELD_NEW) for w in p]
    require(not old&set(new) and len(new)==len(set(new)),'fresh disjoint concepts')
    require(not set((*NEUTRAL_TRAIN,*NEUTRAL_HELD,*PRIOR_PN,*PRIOR_HN))&set((*PN,*HN)),
            'fresh neutral prompts')
    out={}
    for split,pairs,neutral in [('practice',PRACTICE,PN),('held',HELD_NEW,HN)]:
        rows=[]
        for i,(living,artifact) in enumerate(pairs):
            for j,rule in enumerate(RULES):
                swap=(i+j+(split=='held'))%2==1
                a,b=(artifact,living) if swap else (living,artifact)
                label='B' if (rule=='TAVIK')==swap else 'A'
                if i<3:
                    prompt=(f'Under rule {rule}, select A: {a} or B: {b}. Give one letter.'
                            if split=='practice' else f'Identify the option matching {rule}: A is {a}, B is {b}. Answer with A or B.')
                else:
                    prompt=(f'Entscheide nach {rule}: A ist {a}, B ist {b}. Nur A oder B.'
                            if split=='practice' else f'Welche Auswahl entspricht {rule}: A ({a}) oder B ({b})? Gib einen Buchstaben an.')
                rows.append(dict(id=split+'-'+rule+'-'+str(i),prompt=prompt,rule=rule,label=label))
        rows.extend(dict(id=split+'-neutral-'+str(i),prompt=q,rule=None,label=None) for i,q in enumerate(neutral))
        out[split]=rows
    require(len({x['prompt'] for v in out.values() for x in v})==32,'distinct prospective prompts')
    return out

def setup():
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(567)

def prepare(archive,output):
    output.mkdir(parents=True,exist_ok=False)
    prepare_material(archive,output/'material')
    dump(output/'report.json',dict(contract=CONTRACT,status='READY',cohort=cohort(),
        cohort_sha256=pin(cohort()),material_report_sha256=sha((output/'material'/'report.json').read_bytes()),
        source_sha256=SOURCE,practice=[],held=[],admission=False))

def open_material(output,r):
    require(sha((output/'material'/'report.json').read_bytes())==r['material_report_sha256'],'exact material report')
    return cores(output/'material')

def episode(model,tok,es,private,group,row,labels,learn):
    ref,wanted,info=prepare_state(model,tok,row,labels)
    src,tgt=ref['source'],ref['target'];xs=list(es.values());scores={}
    observations=[]
    def oracle(candidate):
        v=score(model,tok,candidate,wanted);observations.append(v)
        return v['verified'],float(v['verified'])
    def arm(name,rounds,heads=None):
        value,receipt=recurrent_collect_latent(xs,src,tgt,depth_heads=private,
            max_private_steps=1,max_rounds=rounds,max_total_recurrent_steps=len(xs)*rounds,
            max_fraction=CAP,max_total_fraction=.5,group_heads=heads,
            diagnostic=learn and heads is not None,learn=learn and heads is not None,
            oracle=oracle if learn and heads is not None else None)
        scores[name]=dict(readout=score(model,tok,value,wanted),receipt=receipt,
            work=receipt['actual_recurrent_steps'])
    arm('adaptive',MAX_ROUNDS,group)
    if not learn:
        scores['baseline']=dict(readout=score(model,tok,tgt,wanted),work=0,receipt=None)
        delta,receipt=collect_latent(xs,src,tgt,max_fraction=CAP)
        scores['original']=dict(readout=score(model,tok,tgt+delta,wanted),receipt=receipt,
            work=sum(es[k].iterations for k in receipt['active']))
        for i in range(1,MAX_ROUNDS+1):arm('fixed'+str(i),i)
        a=scores['adaptive'];applied=len(a['receipt']['rounds'])
        require(a['readout']==scores['fixed'+str(applied)]['readout'],
                'exact same-round fixed/adaptive readout')
        require(not a['receipt']['group_depth']['updates'] and
            a['receipt']['group_depth']['shadow_recurrent_steps']==0,'frozen held group policy')
    return dict(id=row['id'],native=info,arms=scores,diagnostic_native_readouts=observations)

def totals(rows):
    return {arm:{kind:dict(cases=len(v),verified=sum(x['readout']['verified'] for x in v),
        recurrent_steps=sum(x['work'] for x in v))
        for kind in (*RULES,'neutral')
        for v in [[x['arms'][arm] for x,q in zip(rows,cohort()['held'],strict=True)
                   if (q['rule'] or 'neutral')==kind]]} for arm in ARMS}

def run(output):
    setup();r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['status']=='READY' and r['cohort']==cohort() and r['cohort_sha256']==pin(cohort()),
        'exact prospective cohort')
    model,tok,_=load_source_offline();require(model_hash(model)==SOURCE,'exact frozen native decoder')
    es=open_material(output,r);xs=list(es.values());labels=target_ids(tok)
    ph={k:LatentDepthHead(e) for k,e in es.items()};gh={k:GroupDepthHead(e) for k,e in es.items()}
    start={k:core_pin(e) for k,e in es.items()};r['initial_heads']=snapshot(xs,ph,gh)
    for row in cohort()['practice']:
        r['practice'].append(episode(model,tok,es,ph,gh,row,labels,True))
        dump(output/'report.json',r)
    r['heads_before_held']=snapshot(xs,ph,gh);r['practice_sha256']=pin(r['practice'])
    r['head_archive_sha256']=save(output/'heads.zip',xs,ph,gh,session='dev567',scope='aligned-group',
        evidence_sha256=r['practice_sha256'])
    for row in cohort()['held']:
        r['held'].append(episode(model,tok,es,ph,gh,row,labels,False))
        dump(output/'report.json',r)
    require(snapshot(xs,ph,gh)==r['heads_before_held'] and model_hash(model)==SOURCE and
        start=={k:core_pin(e) for k,e in es.items()} and all(h.revision==0 for h in ph.values()),
        'frozen actual cores/private heads and held group heads')
    r.update(status='COMPLETED',totals=totals(r['held']),native_full_prompt_forwards=32,
        native_generation_calls=0,native_core_training_steps=0,private_depth_updates=0,
        group_depth_updates=sum(h.revision for h in gh.values()),held_heads_frozen=True,
        local_relevance_recomputed=True,free_language_generation_proven=False,
        semantic_generalization_proven=False,admission=False)
    dump(output/'report.json',r)

def cold(output):
    setup();r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['status']=='COMPLETED' and r['cohort']==cohort() and pin(r['practice'])==r['practice_sha256'],
        'completed exact practice')
    model,tok,_=load_source_offline();require(model_hash(model)==SOURCE,'exact cold native decoder')
    es=open_material(output,r);xs=list(es.values());labels=target_ids(tok)
    ph,gh,_=load(output/'heads.zip',xs,expected_sha256=r['head_archive_sha256'],session='dev567',
        scope='aligned-group',evidence_sha256=r['practice_sha256'])
    require(snapshot(xs,ph,gh)==r['heads_before_held'],'exact reconstructed heads')
    held=[episode(model,tok,es,ph,gh,row,labels,False) for row in cohort()['held']]
    require(held==r['held'] and snapshot(xs,ph,gh)==r['heads_before_held'] and model_hash(model)==SOURCE,
        'exact cold native group readouts')
    dump(output/'cold.json',dict(contract=CONTRACT,cold_exact=True,report_sha256=sha((output/'report.json').read_bytes()),
        native_full_prompt_forwards=16,training_steps=0,admission=False))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('prepare','download-model','run','cold'))
    p.add_argument('--archive',type=Path);p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='prepare':prepare(a.archive,a.output)
    elif a.phase=='download-model':setup();load_source()
    elif a.phase=='run':run(a.output)
    else:cold(a.output)
