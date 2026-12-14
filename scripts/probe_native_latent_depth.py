"""Actual frozen dev298 Granite GRU specialists, local adaptive latent depth.

Only depth heads learn. Exact original rejected side material; new practice
and held prompts. Native decoder hidden states and full native vocabulary
readout, no generated tokens inside recurrence. No prior cohort retuning.
"""
import argparse,copy,hashlib,json,zipfile
from pathlib import Path
import torch
from safetensors.torch import load_file
from vibeweights.adaptive_latent import AdaptiveLatentExpert
from vibeweights.latent_local_depth import LatentDepthHead,core_pin
from probe_granite_adaptive_latent import (
    TRAIN,HELD,NEUTRAL_TRAIN,NEUTRAL_HELD,RULES,WIDTH,CAP,
    capture,head,check_head,target_ids,load_source,load_source_offline,
    model_hash,tensor_hash,dump)
from vibeweights.dialogue_learning import pin,require

CONTRACT='dev555-native-latent-depth-v1'
ARCHIVE='49377873c1966edcfa3fd2550f694b2eb9c636d6003c450c690479da6c551b58'
REPORT='a3f8008907fcf1e4f2c6f3c50bc5ed769537338faa121773a5236973c58f10cb'
COLD='0a951e56199adb2705ab610e6b87599ac85b229e2163c14bd5346e174f450822'
SOURCE='e49a5de2cd13b4ae8bf6b5f4ba81851c4ebdddf12c9d28a0f426f8bbdf3668b7'
FILES={
 'TAVIK':('fa76c4453f502b32f26de64083324d801f64e149b80d1ff5bfd1904b27fb25c3','477a860cacdec873a854db20060c06919cc579b36d5d2ef847b35168c03ffc66'),
 'NELUM':('72efef0a45e9633a8b93d78c1717ee52e90f973f501e52ef9aa62e25a5813d3b','9e4bf05450afb961260431f858a11b33f0c0965563dcf4f1c3877509d94a40dd')}
PRACTICE=(('rabbit','forklift'),('birch','mug'),('salmon','screwdriver'),
          ('Dachs','Schaufel'),('Pappel','Rucksack'),('Ameise','Schlüsselbund'))
HOLDOUT=(('giraffe','toaster'),('turtle','scissors'),('daisy','radiator'),
         ('Reh','Wasserkocher'),('Ulme','Staubsauger'),('Käfer','Schreibtisch'))
P_NEUTRAL=('What is 4 plus 5?','Give only the letter Q.','Welche Farbe hat Milch?','Nenne das Gegenteil von klein.')
H_NEUTRAL=('Give only the letter J.','What is 9 minus 4?','Nenne die Farbe von Blut.','Was ist das Gegenteil von trocken?')
MAX_DEPTH=3
ARMS=('fixed1','fixed2','fixed3','adaptive')

def sha(data):return hashlib.sha256(data).hexdigest()

def cohort():
    groups={}
    old={w.casefold() for pair in (*TRAIN,*HELD) for w in pair}
    new=[w.casefold() for pair in (*PRACTICE,*HOLDOUT) for w in pair]
    require(not old&set(new) and len(new)==len(set(new)),'fresh disjoint concepts')
    require(not set((*NEUTRAL_TRAIN,*NEUTRAL_HELD))&set((*P_NEUTRAL,*H_NEUTRAL)),
            'fresh neutral prompts')
    for split,pairs,neutral in [('practice',PRACTICE,P_NEUTRAL),('held',HOLDOUT,H_NEUTRAL)]:
        rows=[]
        for i,(living,artifact) in enumerate(pairs):
            for j,rule in enumerate(RULES):
                swap=(i+j+(split=='held'))%2==1
                a,b=(artifact,living) if swap else (living,artifact)
                label='B' if (rule=='TAVIK')==swap else 'A'
                if i<3:
                    q=(f'Use {rule}. Choose A or B: A = {a}; B = {b}. Reply with the letter.'
                       if split=='practice' else f'Which entry satisfies {rule}: A ({a}) or B ({b})? Answer A or B.')
                else:
                    q=(f'Nach {rule}, wähle A oder B: A = {a}; B = {b}. Nur den Buchstaben ausgeben.'
                       if split=='practice' else f'Welche Option passt zu {rule}? A ({a}) oder B ({b})? Antworte A oder B.')
                rows.append(dict(id=split+'-'+rule+'-'+str(i),prompt=q,rule=rule,label=label))
        rows.extend(dict(id=split+'-neutral-'+str(i),prompt=q,rule=None,label=None) for i,q in enumerate(neutral))
        groups[split]=rows
    require(len({x['prompt'] for v in groups.values() for x in v})==32,'distinct fixed prompts')
    return groups

def prepare(archive,output):
    output.mkdir(parents=True,exist_ok=False)
    require(sha(archive.read_bytes())==ARCHIVE,'exact original dev298 archive')
    with zipfile.ZipFile(archive) as z:
        rb=z.read('report.json');cb=z.read('cold.json')
        require(sha(rb)==REPORT and sha(cb)==COLD,'exact original report/cold pins')
        r=json.loads(rb);c=json.loads(cb)
        require(r['status']=='COMPLETED' and not r['a3_bounded_gate'] and r['source_state_before']==SOURCE
                and r['source_unchanged'] and c['cold_exact'] and r['hidden_size']==1024,
                'exact rejected original material')
        for owner,(file_sha,state_sha) in FILES.items():
            name='learned-'+owner
            data=z.read(name+'.safetensors')
            require(sha(data)==file_sha and r['files'][name]==dict(file=file_sha,state=state_sha),
                    'exact original side expert tensor bytes')
            (output/(owner+'.safetensors')).write_bytes(data)
    dump(output/'report.json',dict(contract=CONTRACT,status='READY',cohort=cohort(),cohort_sha256=pin(cohort()),
        source_state_sha256=SOURCE,original_archive_sha256=ARCHIVE,original_report_sha256=REPORT,
        original_a3_gate=False,practice=[],held=[],max_depth=MAX_DEPTH,admission=False))

def cores(output):
    out={}
    for owner,(file_sha,state_sha) in FILES.items():
        path=output/(owner+'.safetensors')
        require(sha(path.read_bytes())==file_sha,'exact side expert file')
        e=AdaptiveLatentExpert(owner,1024,width=WIDTH,iterations=2,max_fraction=CAP)
        e.load_state_dict(load_file(path),strict=True);e.eval().requires_grad_(False)
        require(model_hash(e)==state_sha,'exact actual frozen side weights')
        out[owner]=e
    return out

def snapshot(heads):
    return {k:dict(revision=h.revision,sha256=h.sha256,weights=h.weights.tolist(),
                   core_sha256=h.core_sha256) for k,h in heads.items()}

def restore_heads(es,snap):
    hs={k:LatentDepthHead(e) for k,e in es.items()}
    for k,h in hs.items():
        v=snap[k]
        require(v['core_sha256']==h.core_sha256,'exact depth/core binding')
        h.weights=torch.tensor(v['weights'],dtype=torch.float32)
        h.revision=v['revision'];h.sha256=v['sha256'];h.assert_live(es[k])
    require(snapshot(hs)==snap,'exact restored depth heads')
    return hs

def setup():
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(555)

@torch.inference_mode()
def score(model,tok,value,wanted):
    logits=head(model,value)[0];token=int(logits.argmax())
    return dict(token=token,text=tok.decode([token]),verified=token==wanted,logits_sha256=tensor_hash(logits))

def prepare_state(model,tok,row,labels):
    ref=capture(model,tok,row['prompt'])
    parity=check_head(model,ref)
    original=int(ref['logits'].argmax())
    wanted=labels[row['label']] if row['label'] is not None else original
    return ref,wanted,dict(source_sha256=tensor_hash(ref['source']),target_sha256=tensor_hash(ref['target']),
         baseline_token=original,baseline_text=tok.decode([original]),wanted_token=wanted,head_parity_error=parity)

def episode(model,tok,es,hs,fixed,row,labels,learn):
    ref,wanted,info=prepare_state(model,tok,row,labels)
    result=dict(id=row['id'],native=info,owners={})
    for k,e in es.items():
        assessed=[]
        def oracle(candidate):
            v=score(model,tok,candidate,wanted);assessed.append(v)
            return v['verified'],1. if v['verified'] else 0.
        d,receipt=e.adaptive_residual(ref['source'],ref['target'],hs[k],max_steps=MAX_DEPTH,
            diagnostic=learn,oracle=oracle if learn else None,learn=learn)
        chosen=score(model,tok,ref['target']+d,wanted)
        entry=dict(adaptive=chosen,receipt=receipt,diagnostic_native_readouts=assessed)
        if not learn:
            for depth in range(1,MAX_DEPTH+1):
                with torch.inference_mode():delta=fixed[k][depth].residual(ref['source'],ref['target'])
                entry['fixed'+str(depth)]=score(model,tok,ref['target']+delta,wanted)
                if depth==receipt['actual_recurrent_steps']:
                    require(entry['fixed'+str(depth)]==chosen,'exact same-depth fixed/adaptive native readout')
            require(receipt['update'] is None and receipt['diagnostic_shadow_steps']==0,'frozen held adaptive execution')
        result['owners'][k]=entry
    return result

def fixed_cores(es):
    out={}
    for k,e in es.items():
        out[k]={}
        for depth in range(1,MAX_DEPTH+1):
            q=copy.deepcopy(e);q.iterations=depth
            require(model_hash(q)==model_hash(e),'same fixed policy weights')
            out[k][depth]=q
    return out

def totals(rows):
    result={}
    for owner in RULES:
        result[owner]={}
        for arm in ARMS:
            result[owner][arm]={}
            for kind in (*RULES,'neutral'):
                v=[x['owners'][owner] for x,r in zip(rows,cohort()['held'],strict=True)
                    if (r['rule'] or 'neutral')==kind]
                result[owner][arm][kind]=dict(cases=len(v),verified=sum(x[arm]['verified'] for x in v),
                    recurrent_steps=sum(x['receipt']['actual_recurrent_steps'] if arm=='adaptive' else int(arm[-1]) for x in v))
    return result

def run(output):
    setup();r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['status']=='READY' and r['cohort']==cohort() and r['cohort_sha256']==pin(cohort()),'fixed prospective cohort')
    model,tok,_=load_source_offline()
    require(model_hash(model)==SOURCE,'exact frozen native decoder')
    es=cores(output);hs={k:LatentDepthHead(e) for k,e in es.items()}
    start={k:core_pin(e) for k,e in es.items()};labels=target_ids(tok)
    r['initial_heads']=snapshot(hs)
    for row in cohort()['practice']:
        r['practice'].append(episode(model,tok,es,hs,None,row,labels,True))
        dump(output/'report.json',r)
    r['heads_before_held']=snapshot(hs);fixed=fixed_cores(es)
    for row in cohort()['held']:
        r['held'].append(episode(model,tok,es,hs,fixed,row,labels,False))
        dump(output/'report.json',r)
    require(snapshot(hs)==r['heads_before_held'] and model_hash(model)==SOURCE and
        start=={k:core_pin(e) for k,e in es.items()},'exact frozen core and held head state')
    r.update(status='COMPLETED',totals=totals(r['held']),native_full_prompt_forwards=32,
        native_core_training_steps=0,local_depth_updates=sum(h.revision for h in hs.values()),
        native_generation_calls=0,held_heads_frozen=True,cores_unchanged=True,forced_independent_owner_exposure=True,
        group_gain_proven=False,free_language_generation_proven=False,admission=False)
    dump(output/'report.json',r)

def cold(output):
    setup();r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['status']=='COMPLETED' and r['cohort']==cohort(),'completed exact original run')
    model,tok,_=load_source_offline();require(model_hash(model)==SOURCE,'exact cold native decoder')
    es=cores(output);hs=restore_heads(es,r['heads_before_held']);fixed=fixed_cores(es);labels=target_ids(tok)
    held=[episode(model,tok,es,hs,fixed,row,labels,False) for row in cohort()['held']]
    require(held==r['held'] and snapshot(hs)==r['heads_before_held'] and model_hash(model)==SOURCE,
            'exact cold native latent depth and full readouts')
    dump(output/'cold.json',dict(contract=CONTRACT,cold_exact=True,report_sha256=sha((output/'report.json').read_bytes()),
        training_steps=0,native_full_prompt_forwards=16,admission=False))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('prepare','download-model','run','cold'))
    p.add_argument('--archive',type=Path);p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='prepare':prepare(a.archive,a.output)
    elif a.phase=='download-model':setup();load_source()
    elif a.phase=='run':run(a.output)
    else:cold(a.output)
