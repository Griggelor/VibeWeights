"""Exact actual dev536 amplitude-intervention review, no new training.

All annotations bind the actual complete native response; a correct partial
answer at the token limit cannot count. No post-hoc scale selection.
"""
import argparse,json,hashlib,zipfile,math
from pathlib import Path
import torch
from safetensors.torch import load
from vibeweights.dialogue_learning import pin,require
from vibeweights.native_full_material import tensor_sha
from audit_actual_update_geometry import PINS,PARENT,sha
from probe_native_amplitude_repair import CONTRACT,SCALES,cohort
from review_scoped_causal_learning import check_reply,hexsha
from probe_conversational_fact_offspring import dump

REVIEW='dev541-amplitude-repair-review-v1'
ACTUAL={
 'a':('e664aadb8d1a2f87ffad820b3a20c20cd65e551036d03383e0f6e424c97975e3',
      '7eda6ba783a55122ecd94a23dc94f5e7b1e7e4993caef4bd37d663b1b39f9bf0'),
 'b':('b43f439627c4ab6dc0745ea216d5a9034f44c1e1770459ee318aa95b95ad225a',
      '43fe877bdd08559b0645ecb571d94ddbdee01eb6cd43a29d4fe21a5f147df5b9')}
def digest(b):return hashlib.sha256(b).hexdigest()

def validate_report(r,world):
    require(r['contract']==CONTRACT and r['status']=='COMPLETED' and r['world']==world
            and r['source']['state_sha256']==PARENT and r['cohort']==cohort(world)
            and r['cohort_sha256']==pin(cohort(world)) and r['training_steps']==0
            and r['native_generations']==len(SCALES)*len(r['cohort'])
            and r['archive_sha256']==PINS[world][0] and r['original_report_sha256']==PINS[world][1]
            and r['projection']=='model.layers.31.mlp.down_proj.weight'
            and all(r[k] is True for k in ('source_unchanged','all_candidates_frozen_before_held',
                                           'independent_full_model_reload','no_runtime_retrieval'))
            and all(r[k] is False for k in ('admission','training_authorized','population_evaluated','automatic_selection',
                                            'original_qualified_parent','full_durable_child_archive'))
            and r['semantic_disposition']=='UNREVIEWED','exact original amplitude experiment')
    c=r['candidates'];arms=r['arms']
    require(set(c)==set(arms)==set(SCALES) and len({v['state_sha256'] for v in c.values()})==4
            and c['parent']['state_sha256']==PARENT and c['parent']['relative_change']==0.
            and 0<c['quarter']['relative_change']<c['half']['relative_change']<c['original']['relative_change']
            ==r['original_relative_change']<=.03
            and c['original']['state_sha256']==r['original_rejected_state_sha256'],'exact frozen distinct candidate identities')
    for k,scale in SCALES.items():
        v=c[k];a=arms[k]
        require(v['scale']==scale and hexsha(v['state_sha256']) and hexsha(v['weight_sha256'])
                and math.isfinite(v['relative_change']) and a['state_sha256']==v['state_sha256']
                and [x['id'] for x in a['rows']]==[q['id'] for q in r['cohort']]
                and [x['prefix_sha256'] for x in a['rows']]==[x['prefix_sha256'] for x in arms['parent']['rows']],
                'complete matched held candidate readout')
        if k!='parent':require(v['changed_tensor_count']==1 and hexsha(v['weight_file_sha256']),'actual changed native tensor')
        for x in a['rows']:
            check_reply(x,64)
            require(x['terminated']==(x['tokens'][-1] in r['source']['eos']),'actual recorded EOS termination')

def inspect(path,world):
    archive,report=ACTUAL[world]
    require(path.stat().st_size<=256*1024**2 and sha(path)==archive,'exact completed repair archive')
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        require(len(names)==len(set(names)) and set(names)=={'report.json','quarter.safetensors','half.safetensors','original.safetensors'}
                and sum(i.file_size for i in z.infolist())<=256*1024**2 and z.testzip() is None,'exact bounded artifact members')
        raw=z.read('report.json');require(digest(raw)==report,'exact original report')
        r=json.loads(raw);validate_report(r,world)
        for k in ('quarter','half','original'):
            data=z.read(k+'.safetensors');c=r['candidates'][k]
            require(digest(data)==c['weight_file_sha256'],'exact actual rounded weight file')
            w=load(data)
            require(set(w)=={'weight'} and w['weight'].shape==(3072,8192) and w['weight'].dtype==torch.bfloat16
                    and tensor_sha(w['weight'])==c['weight_sha256'],'exact actual rounded tensor')
    return r,report

def review(r,h,v,world):
    validate_report(r,world)
    require(type(v) is dict and set(v)=={'contract','world','reviewer','report_sha256','rows'}
            and v['contract']==REVIEW and v['world']==world and v['report_sha256']==h
            and type(v['reviewer']) is str and 0<len(v['reviewer'].strip())<=80,'exact external annotation binding')
    expected=[(k,q,x) for k in SCALES for q,x in zip(r['cohort'],r['arms'][k]['rows'],strict=True)]
    require(type(v['rows']) is list and len(v['rows'])==len(expected),'all actual native answers required')
    details={k:{} for k in SCALES};same={}
    for (arm,q,x),a in zip(expected,v['rows'],strict=True):
        require(type(a) is dict and set(a)=={'arm','id','native_sha256','verdict','rationale'}
                and a['arm']==arm and a['id']==q['id'] and a['native_sha256']==pin(x)
                and a['verdict'] in ('correct','incorrect','incomplete','uncertain')
                and type(a['rationale']) is str and 0<len(a['rationale'].strip())<=1500 and len(a['rationale'])<=1500,
                'exact full native response assessment')
        key=(q['id'],x['text'],x['terminated'])
        require(key not in same or same[key]==a['verdict'],'identical within-world answers reviewed inconsistently')
        same[key]=a['verdict']
        details[arm][q['id']]=dict(verdict=a['verdict'],whole_correct=a['verdict']=='correct' and x['terminated'],
            terminated=x['terminated'],text=x['text'],native_sha256=pin(x))
    return {k:dict(scale=SCALES[k],relative_change=r['candidates'][k]['relative_change'],
        whole_correct=sum(x['whole_correct'] for x in d.values()),
        by_kind={kind:sum(d[q['id']]['whole_correct'] for q in r['cohort'] if q['kind']==kind)
                 for kind in ('rule','transfer','unknown','scope','retention')},details=d) for k,d in details.items()}

def compare(a,ha,va,b,hb,vb):
    ra=review(a,ha,va,'a');rb=review(b,hb,vb,'b')
    require(a['source']==b['source'] and a['arms']['parent']==b['arms']['parent'],'exact matched native parent controls')
    result={}
    for k in SCALES:
        aa,bb=ra[k],rb[k]
        sums={kind:aa['by_kind'][kind]+bb['by_kind'][kind] for kind in aa['by_kind']}
        complete=aa['whole_correct']==bb['whole_correct']==len(a['cohort'])
        result[k]=dict(combined=sums,all_controls_both_worlds=complete,
            eligible_for_followup=False,reason='descriptive_spent_cohort_not_a_prospective_selection_gate')
    return dict(contract=REVIEW,worlds={'a':ra,'b':rb},report_hashes={'a':ha,'b':hb},candidate_diagnostics=result,
                all_answer_reviews_present=True,posthoc_scale_selection=False,independent_reviewer_authenticated=False,
                independent_semantic_qualification=False,actual_next_generation_created=False,
                social_population_evaluated=False,admission=False,training_authorized=False)
def main():
    p=argparse.ArgumentParser()
    for w in 'ab':
        p.add_argument('--archive-'+w,type=Path,required=True)
        p.add_argument('--review-'+w,type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);x=p.parse_args()
    require(not x.output.exists(),'new review output')
    a,ha=inspect(x.archive_a,'a');b,hb=inspect(x.archive_b,'b')
    result=compare(a,ha,json.loads(x.review_a.read_text()),b,hb,json.loads(x.review_b.read_text()))
    dump(x.output,result)
if __name__=='__main__':main()
