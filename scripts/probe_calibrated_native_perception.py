"""Prospective residual contextual perception comparison on a new cohort."""
import argparse,json,shutil,hashlib
from pathlib import Path
from vibeweights.native_contextual_perception import CalibratedNativePerception,CALIBRATION
from vibeweights.native_full_material import stage,state_sha
from vibeweights.dialogue_learning import pin
from probe_native_bootstrap_comparison import load_candidate,model_hash,require
from probe_native_contextual_perception import cosine,lexical
from probe_conversational_fact_offspring import dump
CONTRACT='dev517-calibrated-perception-v1'
OWNER='perception-517'
TRIPLES=(
 ('Which gas is essential for human cellular respiration?',
  'Name the gas human cells use in aerobic energy production.',
  'Which gas is released by human cellular respiration?'),
 ('How does a liquid change when it reaches its freezing point and loses heat?',
  'Describe the transition from fluid to solid as thermal energy is removed.',
  'How does a liquid change when it reaches its boiling point and gains heat?'),
 ('A freely falling ball has downward acceleration. What happens to its downward speed?',
  'For an object already descending under gravity, explain the change of speed.',
  'A freely falling ball has downward velocity. Is its acceleration necessarily zero?'),
 ('A recipe names flour and water but gives no quantity of flour. Can the flour mass be determined?',
  'Is the required amount of a named ingredient knowable if its measurement was never specified?',
  'A recipe names flour and water and specifies 200 grams of flour. Can the flour mass be determined?'),
 ('An earlier report contradicts a later controlled observation. What should happen to the earlier hypothesis?',
  'How should a provisional explanation be treated when new reliable evidence conflicts with it?',
  'An earlier report agrees with a later controlled observation. What should happen to the earlier hypothesis?'),
 ('Where is the principal administrative seat of Greece?',
  'Name the capital city of the Greek state.',
  'Where is the principal administrative seat of Greenland?'),
)
def setup():
    import torch
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(517)
def cohort():
    rows=[dict(id=f'{i}-{kind}',question=q) for i,t in enumerate(TRIPLES)
          for kind,q in zip(('anchor','paraphrase','contrast'),t,strict=True)]
    require(len({x['question'] for x in rows})==len(rows)==18
            and not set(CALIBRATION)&{x['question'] for x in rows},'fixed disjoint calibration and new diagnostic')
    return rows
def summarize(rows,receipts):
    require([r['id'] for r in rows]==[x['id'] for x in receipts],'exact frozen cohort order')
    result=[]
    for i in range(len(TRIPLES)):
        a,b,c=(v['perception'] for v in receipts[3*i:3*i+3])
        p,q,r=(v['question'] for v in rows[3*i:3*i+3])
        detail=dict(triple=i)
        for key,x,y,z in [('raw',a['raw']['impulse'],b['raw']['impulse'],c['raw']['impulse']),
                          ('residual',a['impulse'],b['impulse'],c['impulse'])]:
            near,far=cosine(x,y),cosine(x,z)
            detail.update({key+'_paraphrase':near,key+'_contrast':far,key+'_preference':near>far})
        ln,lf=lexical(p,q),lexical(p,r)
        detail.update(lexical_paraphrase=ln,lexical_contrast=lf,lexical_preference=ln>lf)
        result.append(detail)
    return dict(pairs=result,total=len(result),**{k+'_preference_count':sum(x[k+'_preference'] for x in result)
                                                for k in ('raw','residual','lexical')})
def materialize(output,material):
    from huggingface_hub import snapshot_download
    setup();output.mkdir(parents=True,exist_ok=False)
    m,t,info=load_candidate('granite',offline=True)
    state=model_hash(m);require(state==info['state_sha256'],'exact source')
    root=Path(snapshot_download(repo_id=info['repo'],revision=info['revision'],local_files_only=True))
    payload=sum(x.numel()*x.element_size() for x in m.state_dict().values())
    require(shutil.disk_usage(material.parent).free>=payload+512*1024**2,'owned material disk budget')
    digest=stage(m,info,root,material,owner=OWNER,expected_state=state)
    shutil.copyfile(material/'manifest.json',output/'manifest.json')
    dump(output/'report.json',dict(contract=CONTRACT,status='MATERIAL_STAGED',source=info,manifest_sha256=digest,
              cohort=cohort(),cohort_sha256=pin(cohort()),calibration_text=list(CALIBRATION),
              calibration_text_sha256=pin(CALIBRATION),owned_payload_bytes=payload,training_steps=0,admission=False,
              full_material_uploaded=False))
def run(output,material):
    setup();r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['contract']==CONTRACT and r['status']=='MATERIAL_STAGED' and r['cohort']==cohort()
            and r['calibration_text']==list(CALIBRATION),'exact staged prospective comparison')
    e=CalibratedNativePerception(material,r['manifest_sha256'])
    require(e.base.state==r['source']['state_sha256'],'exact frozen perception source')
    r.update(calibration=e.calibration,center=e.center,calibration_sha256=e.calibration_sha256,
             center_sha256=e.center_sha256,source_sha256=e.source_sha256,rows=[])
    dump(output/'report.json',r)
    for row in cohort():
        v=e.encode(row['question'])
        require(v['question_sha256']==pin(row['question']),'exact contextual input')
        r['rows'].append(dict(id=row['id'],perception=v));dump(output/'report.json',r);print(row['id'],flush=True)
    r.update(status='COMPLETED',geometry=summarize(cohort(),r['rows']),source_unchanged=state_sha(e.base.model)==e.base.state,
             calibration_native_forwards=len(CALIBRATION),evaluation_native_forwards=len(cohort()),
             generalized_semantic_perception_proven=False,natural_activation_proven=False,
             native_weight_learning=False,primary_method='fixed-centroid-residual',held_method_selection=False)
    dump(output/'report.json',r)
def cold(output,material):
    setup();r=json.loads((output/'report.json').read_text(encoding='utf-8'))
    require(r['status']=='COMPLETED','exact completed comparison')
    e=CalibratedNativePerception(material,r['manifest_sha256'])
    require(e.calibration==r['calibration'] and e.center==r['center'] and e.source_sha256==r['source_sha256'],
            'exact cold calibration')
    for i in (0,9,15):
        require(e.encode(r['cohort'][i]['question'])==r['rows'][i]['perception'],'exact cold anchor')
    dump(output/'cold.json',dict(contract=CONTRACT,cold_exact=True,report_sha256=hashlib.sha256((output/'report.json').read_bytes()).hexdigest(),
                                calibration_exact=True,anchor_indices=[0,9,15],training_steps=0,admission=False))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('prepare','stage','run','cold'),required=True)
    p.add_argument('--output',type=Path);p.add_argument('--material',type=Path);a=p.parse_args()
    if a.phase=='prepare':
        setup();load_candidate('granite')
    elif a.phase=='stage':materialize(a.output,a.material)
    elif a.phase=='run':run(a.output,a.material)
    else:cold(a.output,a.material)
