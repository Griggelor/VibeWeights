"""New counterbalanced side material; frozen exact native Granite, fixed two-step processing."""
import argparse,json
from pathlib import Path
import torch
from safetensors.torch import save_file,load_file
from vibeweights.adaptive_latent import AdaptiveLatentExpert,collect_latent
from vibeweights.dialogue_learning import pin,require
from probe_granite_adaptive_latent import fit,capture,check_head,WIDTH,CAP,STEPS,RULES
from probe_native_latent_depth import (prepare as prepare_material,cores,prepare_state,score,SOURCE,sha,
    load_source,load_source_offline,model_hash,target_ids,tensor_hash,dump)
from cohort_native_competence import cohort,summarize,qualification,ARMS

CONTRACT='dev575-counterbalanced-native-competence-v1'
SEED=575

def setup():
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(SEED)

def prepare(archive,output):
    output.mkdir(parents=True,exist_ok=False)
    prepare_material(archive,output/'material')
    dump(output/'report.json',dict(contract=CONTRACT,status='READY',cohort=cohort(),cohort_sha256=pin(cohort()),
        material_report_sha256=sha((output/'material'/'report.json').read_bytes()),source_sha256=SOURCE,
        files={},training={},held=[],admission=False))

def open_original(output,r):
    require(sha((output/'material'/'report.json').read_bytes())==r['material_report_sha256'],'exact material report')
    return cores(output/'material')

def fresh(owner):
    return AdaptiveLatentExpert(owner,1024,width=WIDTH,iterations=2,max_fraction=CAP)

def restore(output,r):
    out={}
    for mode in ('trained','self-only'):
        out[mode]={}
        for owner in RULES:
            k=mode+'-'+owner;p=output/(k+'.safetensors');v=r['files'][k]
            require(sha(p.read_bytes())==v['file'],'exact new side tensor file')
            e=fresh(owner);e.load_state_dict(load_file(p),strict=True);e.eval().requires_grad_(False)
            require(model_hash(e)==v['state'],'exact reconstructed new side core')
            out[mode][owner]=e
    return out

@torch.inference_mode()
def evaluate(model,tok,row,labels,original,trained):
    ref,wanted,info=prepare_state(model,tok,row,labels)
    src,tgt=ref['source'],ref['target'];out={}
    for arm in ARMS:
        if arm=='baseline':value=tgt;active=[];work=0;receipt=None
        else:
            pool=original if arm=='original' else trained['self-only' if arm=='self-only' else 'trained']
            xs=[e for k,e in sorted(pool.items()) if arm!='remove-'+k]
            source=tgt if arm=='self-only' else src.roll(31,dims=-1) if arm=='shuffle' else src
            delta,receipt=collect_latent(xs,source,tgt,max_fraction=CAP)
            value=tgt+delta;active=receipt['active'];work=sum(pool[k].iterations for k in active)
        out[arm]=dict(readout=score(model,tok,value,wanted),active=active,work=work,receipt=receipt)
    return dict(id=row['id'],native=info,arms=out)

def run(output):
    setup();r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['status']=='READY' and r['cohort']==cohort() and r['cohort_sha256']==pin(cohort()),'fixed prospective cohort')
    model,tok,_=load_source_offline();model.eval().requires_grad_(False)
    require(model_hash(model)==SOURCE,'exact frozen native decoder')
    labels=target_ids(tok);original=open_original(output,r)
    cache=[{**q,**capture(model,tok,q['prompt'])} for q in cohort()['train']]
    r['training_states']=[dict(id=q['id'],source=tensor_hash(q['source']),target=tensor_hash(q['target']),
        parity_error=check_head(model,q)) for q in cache]
    trained={'trained':{},'self-only':{}}
    for i,owner in enumerate(RULES):
        for mode in trained:
            torch.manual_seed(SEED+i);e=fresh(owner);k=mode+'-'+owner
            result=fit(model,e,cache,owner,'self-only' if mode=='self-only' else 'learned',labels)
            require(result['steps']==STEPS and result['before']!=result['after'],'actual new material training')
            r['training'][k]=result
            p=output/(k+'.safetensors');save_file(e.state_dict(),p)
            r['files'][k]=dict(file=sha(p.read_bytes()),state=model_hash(e))
            trained[mode][owner]=e
            dump(output/'report.json',r)
        require(r['training']['trained-'+owner]['before']==r['training']['self-only-'+owner]['before'],
            'matched initialization')
    del cache
    for row in cohort()['held']:
        r['held'].append(evaluate(model,tok,row,labels,original,trained));dump(output/'report.json',r)
    require(model_hash(model)==SOURCE and all(model_hash(e)==r['files'][mode+'-'+k]['state']
        for mode,es in trained.items() for k,e in es.items()),'frozen held material')
    s=summarize(r['held']);r.update(status='COMPLETED',totals=s,qualification=qualification(s),
        native_full_prompt_forwards=108,native_generation_calls=0,native_core_training_steps=0,
        side_training_steps=4*STEPS,halting_learning=False,held_material_frozen=True,admission=False)
    dump(output/'report.json',r)

def cold(output):
    setup();r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['status']=='COMPLETED' and r['cohort']==cohort() and r['cohort_sha256']==pin(cohort()),'exact completed report')
    model,tok,_=load_source_offline();model.eval().requires_grad_(False)
    require(model_hash(model)==SOURCE,'exact cold native decoder')
    original=open_original(output,r);trained=restore(output,r);labels=target_ids(tok)
    held=[evaluate(model,tok,row,labels,original,trained) for row in cohort()['held']]
    require(held==r['held'] and summarize(held)==r['totals'] and qualification(r['totals'])==r['qualification']
        and model_hash(model)==SOURCE,'exact cold native competence readouts')
    dump(output/'cold.json',dict(contract=CONTRACT,cold_exact=True,report_sha256=sha((output/'report.json').read_bytes()),
        training_steps=0,native_full_prompt_forwards=36,admission=False))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',required=True,choices=('prepare','download-model','run','cold'))
    p.add_argument('--archive',type=Path);p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='prepare':prepare(a.archive,a.output)
    elif a.phase=='download-model':setup();load_source()
    elif a.phase=='run':run(a.output)
    else:cold(a.output)
