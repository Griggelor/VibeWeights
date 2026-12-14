"""Prospective paired full-text review of dev528; evidence only.

The evaluator accepts explicit external annotations, never generates answers
or authorizes a birth. Both opposing histories and all held outputs matter.
"""
import argparse,json,hashlib,zipfile,re
from pathlib import Path
from vibeweights.dialogue_learning import pin,require
from probe_scoped_causal_learning import CONTRACT,ARMS,HELD,ANCHORS,cohort
from vibeweights.native_aligned_offspring import STEPS,CAP
from probe_conversational_fact_offspring import dump

REVIEW='dev529-crossworld-retention-review-v1'
PARENT='d4d1de496bc82b45863554640a2f6ee89b01f03213d24c3de36a16c2c6ca64e2'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digest(x):return hashlib.sha256(x).hexdigest()
def hexsha(x):return type(x) is str and re.fullmatch('[a-f0-9]{64}',x) is not None
def check_reply(x,limit):
    require(type(x['text']) is str and type(x['terminated']) is bool
            and hexsha(x['prefix_sha256']) and type(x['prefix_tokens']) is int and 0<x['prefix_tokens']<=384
            and type(x['tokens']) is list and 0<len(x['tokens'])<=limit
            and all(type(t) is int and t>=0 for t in x['tokens']),'complete bounded native response')
def inspect(path,expected):
    require(hexsha(expected) and path.stat().st_size<=256*1024**2 and sha(path)==expected,'exact original native archive')
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        require(len(names)==len(set(names)) and 'report.json' in names and z.getinfo('report.json').file_size<=2*1024**2
                and sum(i.file_size for i in z.infolist())<=512*1024**2 and z.testzip() is None,'bounded native artifact')
        raw=z.read('report.json');r=json.loads(raw)
        saved={k+'.safetensors' for k,v in r['construction'].items() if v['status']=='CONSTRUCTED'}
        require(set(names)=={'source.sqlite','bundle.json','compiled.json','report.json'}|saved,'exact complete native archive members')
        require(digest(z.read('source.sqlite'))==r['source_journal_sha256'],'exact source journal')
        for filename,key in [('bundle.json','source_bundle'),('compiled.json','compiled_sha256')]:
            x=json.loads(z.read(filename))
            require(set(x)=={'payload','sha256'} and pin(x['payload'])==x['sha256']==r[key],'exact source material digest')
        for n in saved:
            with z.open(n) as f:d=hashlib.file_digest(f,'sha256').hexdigest()
            require(d==r['construction'][n[:-12]]['weight_file_sha256'],'exact saved rounded native tensor')
    return r,digest(raw)
def validate_report(r,world):
    rows=cohort(world)
    require(r['contract']==CONTRACT and r['status']=='COMPLETED' and r['world']==world
            and r['source']['state_sha256']==PARENT and r['cohort']==rows and r['cohort_sha256']==pin(rows)
            and r['source_unchanged'] is True and r['all_candidates_frozen_before_held'] is True
            and r['independent_full_model_reload'] is True and r['full_durable_child_archive'] is False
            and r['formal_qualification'] is False and r['dev485_waiver'] is False and r['admission'] is False
            and r['population_evaluated'] is False and r['training_authorized'] is False
            and r['semantic_disposition']=='UNREVIEWED','exact prospective experimental disposition')
    cc=r['construction'];arms=r['arms']
    require(set(cc)==set(ARMS),'all preregistered candidates accounted for')
    constructed=[k for k in ARMS if cc[k]['status']=='CONSTRUCTED']
    require(set(arms)=={'parent','clone','explicit-reference',*constructed}
            and r['training_steps']==STEPS*len(constructed)
            and r['native_held_generations']==len(arms)*len(rows)
            and r['native_rehearsal_generations']==len(arms)*len(ANCHORS)
            and arms['parent']==arms['clone'] and arms['parent']['rehearsal']==r['anchors'],'complete matched controls')
    for k in ARMS:
        c=cc[k]
        require(c['status'] in ('PROBE_REFUSED','CONSTRUCTED') and c['basis']==k
                and c['parent_state_sha256']==PARENT and c['admission'] is False
                and c['formal_qualification'] is False,'explicit candidate disposition')
        if k not in constructed:
            require(c['steps']==0 and not c['probe']['passed'],'failed candidate not fitted')
            continue
        require(c['steps']==STEPS and c['relative_cap']==CAP and c['probe']['passed'] is True
                and 0<c['realized_relative_change']<=CAP and c['source_unchanged'] is True
                and hexsha(c['state_sha256']) and c['state_sha256']!=PARENT
                and c['rounded_interference']['rounded_weight_sha256']==c['candidate_weight_sha256'],
                'exact bounded native candidate')
        if k=='protected':
            require(c['protection_geometry']['anchor_cache_sha256']==r['anchor_cache_sha256']
                    and c['protection_geometry']['basis_sha256']==c['probe']['basis_sha256']
                    and c['protection_geometry']['unrounded_relative_activation_leakage']<=1e-6,
                    'actual protection identity')
    for k,arm in arms.items():
        require(arm['state_sha256']==(cc[k]['state_sha256'] if k in cc else PARENT)
                and [v['id'] for v in arm['rows']]==[v['id'] for v in rows]
                and [v['question'] for v in arm['rehearsal']]==list(ANCHORS),'complete native readout order')
        for v in arm['rows']:check_reply(v,64)
        for v in arm['rehearsal']:check_reply(v,20)
        if k!='explicit-reference':
            require([v['prefix_sha256'] for v in arm['rows']]==[v['prefix_sha256'] for v in arms['parent']['rows']],
                    'same context-free native prompts')
    return constructed
def review_world(r,h,v,world):
    built=validate_report(r,world)
    require(type(v) is dict and set(v)=={'contract','world','reviewer','report_sha256','rows'}
            and v['contract']==REVIEW and v['world']==world and v['report_sha256']==h
            and type(v['reviewer']) is str and 0<len(v['reviewer'].strip())<=80,'exact external annotation binding')
    order=['parent','clone','explicit-reference',*built]
    expected=[(k,q,x) for k in order for q,x in zip(cohort(world),r['arms'][k]['rows'],strict=True)]
    require(type(v['rows']) is list and len(v['rows'])==len(expected),'review every actual held answer')
    summary={k:{} for k in order};same={}
    for (arm,q,x),a in zip(expected,v['rows'],strict=True):
        require(type(a) is dict and set(a)=={'arm','id','native_sha256','verdict','rationale'}
                and a['arm']==arm and a['id']==q['id'] and a['native_sha256']==pin(x)
                and a['verdict'] in ('correct','incorrect','incomplete','uncertain')
                and type(a['rationale']) is str and 0<len(a['rationale'].strip())<=1500 and len(a['rationale'])<=1500,
                'bound complete answer and reason assessment')
        key=(q['id'],x['text'],x['terminated'])
        require(key not in same or same[key]==a['verdict'],'identical answer reviewed inconsistently')
        same[key]=a['verdict']
        summary[arm][q['id']]=dict(verdict=a['verdict'],whole_correct=a['verdict']=='correct' and x['terminated'],
            text=x['text'],terminated=x['terminated'])
    results={}
    for arm,values in summary.items():
        results[arm]=dict(whole_correct=sum(x['whole_correct'] for x in values.values()),
            by_kind={kind:sum(values[q['id']]['whole_correct'] for q in cohort(world) if q['kind']==kind)
                     for kind in ('rule','transfer','unknown','scope','retention')},
            rehearsal_exact_count=sum(a==b for a,b in zip(r['arms'][arm]['rehearsal'],r['anchors'],strict=True)),
            details=values)
    return results

def compare(a,ha,va,b,hb,vb):
    ra=review_world(a,ha,va,'a');rb=review_world(b,hb,vb,'b')
    require(a['source']==b['source'] and a['anchors']==b['anchors']
            and a['arms']['parent']==b['arms']['parent'],'same parent and identical context-free control')
    require(a['source_bundle']!=b['source_bundle'] and a['compiled_sha256']!=b['compiled_sha256'],
            'different opposing current training histories')
    gates={}
    for k in ARMS:
        if k not in ra or k not in rb:
            gates[k]=dict(eligible_for_followup=False,reason='missing_actual_candidate')
            continue
        aa,bb=ra[k],rb[k]
        reversal=all(aa['details'][id]['whole_correct'] and bb['details'][id]['whole_correct']
                     and aa['details'][id]['text'].strip().casefold()!=bb['details'][id]['text'].strip().casefold()
                     for id,kind,_ in HELD if kind in ('rule','transfer'))
        complete=aa['whole_correct']==bb['whole_correct']==len(HELD)
        gain=(aa['by_kind']['rule']+aa['by_kind']['transfer']>ra['parent']['by_kind']['rule']+ra['parent']['by_kind']['transfer']
              and bb['by_kind']['rule']+bb['by_kind']['transfer']>rb['parent']['by_kind']['rule']+rb['parent']['by_kind']['transfer'])
        distinct=a['construction'][k]['state_sha256']!=b['construction'][k]['state_sha256']
        gates[k]=dict(eligible_for_followup=bool(reversal and complete and gain and distinct),
            crossworld_reversal=reversal,all_held_correct=complete,parent_gain_both=gain,distinct_states=distinct,
            reason='bounded_followup_only' if reversal and complete and gain and distinct else 'no_competence_followup')
    return dict(contract=REVIEW,worlds={'a':ra,'b':rb},report_hashes={'a':ha,'b':hb},candidate_diagnostics=gates,
                independent_reviewer_authenticated=False,independent_semantic_qualification=False,
                social_population_evaluated=False,actual_next_generation_created=False,
                admission=False,training_authorized=False)
def main():
    p=argparse.ArgumentParser()
    for w in 'ab':
        p.add_argument('--archive-'+w,type=Path,required=True);p.add_argument('--sha-'+w,required=True)
        p.add_argument('--review-'+w,type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);x=p.parse_args()
    require(not x.output.exists(),'new review output')
    a,ha=inspect(x.archive_a,x.sha_a);b,hb=inspect(x.archive_b,x.sha_b)
    result=compare(a,ha,json.loads(x.review_a.read_text()),b,hb,json.loads(x.review_b.read_text()))
    dump(x.output,result)
if __name__=='__main__':main()
