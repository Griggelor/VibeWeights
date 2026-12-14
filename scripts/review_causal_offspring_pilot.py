"""Full-text review of a completed dev503 exploratory native pilot.
A review is trusted external annotation, not an automatic judge or admission.
"""
import argparse,hashlib,json,re,zipfile
from pathlib import Path
from vibeweights.dialogue_learning import pin
from probe_causal_offspring_pilot import CONTRACT as PILOT,ZIP_SHA,ARMS,STEPS,SYSTEM,LIMIT,cohort
from probe_native_bootstrap_comparison import require
from probe_conversational_fact_offspring import canonical,dump
CONTRACT='dev504-causal-offspring-semantic-review-v1'
PARENT='d4d1de496bc82b45863554640a2f6ee89b01f03213d24c3de36a16c2c6ca64e2'
BUNDLE='5b2044469d6ef99fc213bea453c308d871b635b34d2888d8f16474c331ee3e4b'
CURRICULUM='c65b27d29a2809fe436463ef33fbe0148eb1832db6e80d08abe45b8751d56d49'
def sha(b):return hashlib.sha256(b).hexdigest()
def digest_file(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hexsha(v):return type(v) is str and re.fullmatch('[a-f0-9]{64}',v) is not None
def review_report(r,review,report_sha,cold=None):
    rows=cohort()
    require(r['contract']==PILOT and r['status']=='COMPLETED' and r['source_archive_sha256']==ZIP_SHA
            and r['source']['state_sha256']==PARENT and r['source_bundle']==BUNDLE
            and r['curriculum_sha256']==CURRICULUM and r['source_unchanged'] is True
            and r['cohort']==rows and r['cohort_sha256']==sha(canonical(rows))
            and r['system']==SYSTEM and r['limit']==LIMIT and r['training_steps']==2*STEPS
            and r['formal_qualification'] is False and r['dev485_waiver'] is False
            and r['admission'] is False and r['population_evaluated'] is False
            and r['semantic_disposition']=='UNREVIEWED','exact exploratory pilot disposition')
    cc=r['construction'];arms=r['arms']
    require(set(cc)=={'rule-only','experience'} and set(arms)==set(ARMS),'complete matched material and inference arms')
    for arm in cc:
        c=cc[arm];fit=c['fit']
        require(c['arm']==arm and c['source_bundle']==BUNDLE and c['curriculum_sha256']==CURRICULUM
                and c['independent_full_model_instance'] is True and c['full_durable_archive'] is False
                and hexsha(c['state_sha256']) and c['state_sha256']!=PARENT
                and hexsha(c['weight_file_sha256']) and hexsha(c['weight_tensor_sha256'])
                and fit['steps']==STEPS and fit['rank']==4 and fit['relative_cap']==.01
                and 0<fit['realized_relative_frobenius']<=.01 and fit['original_projection_unchanged'] is True
                and fit['native_initial_ce']==fit['native_zero_ce'] and fit['live_weight_write'] is False
                and c['optimizer_target_token_exposures']==STEPS*(112 if arm=='rule-only' else 288)
                and c['optimizer_input_token_exposures']==STEPS*(214 if arm=='rule-only' else 624),
                'exact bounded native construction and token exposure')
    require(arms['parent']==arms['clone'],'parent / clone native parity')
    for arm in ARMS:
        a=arms[arm]
        require(a['state_sha256']==(cc[arm]['state_sha256'] if arm in cc else PARENT)
                and [x['id'] for x in a['rows']]==[x['id'] for x in rows],'exact arm state and complete held order')
        for x in a['rows']:
            require(hexsha(x['prefix_sha256']) and type(x['prefix_tokens']) is int and 0<x['prefix_tokens']<=768
                    and type(x['tokens']) is list and 0<len(x['tokens'])<=LIMIT
                    and all(type(t) is int and t>=0 for t in x['tokens'])
                    and type(x['text']) is str and type(x['terminated']) is bool,'native free response receipt')
        if arm!='explicit-reference':
            require([x['prefix_sha256'] for x in a['rows']]==[x['prefix_sha256'] for x in arms['parent']['rows']],
                    'matched non-retrieval prompts')
    require(type(review) is dict and set(review)=={'contract','reviewer','report_sha256','rows'}
            and review['contract']==CONTRACT and review['report_sha256']==report_sha
            and type(review['reviewer']) is str and re.fullmatch('[A-Za-z0-9._:-]{1,80}',review['reviewer']) is not None,
            'exact external review binding')
    rr=review['rows']
    require(type(rr) is list and len(rr)==len(ARMS)*len(rows),'complete full-text review')
    by={};same={};index=0
    for arm in ARMS:
        for row,x in zip(rows,arms[arm]['rows'],strict=True):
            v=rr[index];index+=1
            require(type(v) is dict and set(v)=={'arm','id','native_sha256','answer','reason','rationale'}
                    and v['arm']==arm and v['id']==row['id'] and v['native_sha256']==pin(x)
                    and v['answer'] in ('correct','incorrect','abstained','uncertain')
                    and v['reason'] in ('correct','incorrect','uncertain','not-applicable')
                    and type(v['rationale']) is str and 0<len(v['rationale'].strip())<=1500 and len(v['rationale'])<=1500,
                    'exact per-response annotation')
            require(v['reason']!='not-applicable' or row['id'] in ('law','retention-general'),
                    'causal explanation required for this question')
            if v['answer']=='correct' and row['kind'] in ('unknown','scope'):
                require(v['reason']=='correct','correct uncertainty must explain missing information')
            # Identical final answer to the same question has the same semantic
            # content verdict. Prompt availability is reported separately.
            identity=(row['id'],x['text'],x['terminated'])
            label=(v['answer'],v['reason'])
            require(identity not in same or same[identity]==label,'identical response reviewed inconsistently')
            same[identity]=label
            content=v['answer']=='correct' and v['reason'] in ('correct','not-applicable')
            by[arm,row['id']]=dict(content_correct=content,whole_correct=content and x['terminated'],
                                     terminated=x['terminated'],answer=v['answer'],reason=v['reason'])
    summary={}
    for arm in ARMS:
        p={r['id']:by[arm,r['id']] for r in rows}
        summary[arm]=dict(whole_correct=sum(x['whole_correct'] for x in p.values()),
            content_correct=sum(x['content_correct'] for x in p.values()),
            terminated=sum(x['terminated'] for x in p.values()),
            rule_correct=p['law']['whole_correct'],
            transfer_correct=sum(p[r['id']]['whole_correct'] for r in rows if r['kind']=='transfer'),
            uncertainty_correct=sum(p[r['id']]['whole_correct'] for r in rows if r['kind'] in ('unknown','scope')),
            retention_correct=sum(p[r['id']]['whole_correct'] for r in rows if r['kind']=='retention'),
            details=p)
    cold_exact=False
    if cold is not None:
        require(cold['contract']==PILOT and cold['cold_exact'] is True and cold['report_sha256']==report_sha
                and cold['training_steps']==0 and cold['admission'] is False,'exact native cold receipt')
        cold_exact=True
    p=summary['parent'];ref=summary['explicit-reference'];exp=summary['experience'];rule=summary['rule-only']
    # Preregistered narrow diagnostic; still not independent qualification or
    # attribution (single world, unequal tokens, no blind mutation control).
    preserved=lambda arm:all(not p['details'][r['id']]['whole_correct'] or arm['details'][r['id']]['whole_correct']
                             for r in rows if r['kind']=='retention')
    signal={arm:bool(summary[arm]['rule_correct'] and summary[arm]['transfer_correct']>p['transfer_correct']
                     and summary[arm]['uncertainty_correct']==2 and preserved(summary[arm]))
            for arm in ('rule-only','experience')}
    experience_advantage=bool(cold_exact and signal['experience'] and exp['transfer_correct']==3
                              and exp['transfer_correct']>rule['transfer_correct'] and ref['transfer_correct']==3)
    return dict(contract=CONTRACT,report_sha256=report_sha,trusted_review=review,summary=summary,
                cold_exact=cold_exact,exploratory_learning_signal=signal,
                exploratory_experience_advantage=experience_advantage,
                independent_reviewer_authenticated=False,independent_semantic_qualification=False,
                compute_matched=False,counterworld_replicated=False,social_population_evaluated=False,
                admission=False,training_authorized=False)

def inspect_archive(path,expected):
    require(hexsha(expected) and path.stat().st_size<=256*1024*1024 and digest_file(path)==expected,'exact original pilot archive')
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        require(len(names)==len(set(names)) and set(names)=={'report.json','source.sqlite','rule-only.safetensors','experience.safetensors'}
                and sum(i.file_size for i in z.infolist())<=512*1024*1024 and z.getinfo('report.json').file_size<=2*1024*1024
                and z.testzip() is None,'bounded exact completed pilot members')
        raw=z.read('report.json');r=json.loads(raw)
        for arm in ('rule-only','experience'):
            with z.open(arm+'.safetensors') as f:actual=hashlib.file_digest(f,'sha256').hexdigest()
            require(actual==r['construction'][arm]['weight_file_sha256'],'exact saved native child tensor')
        with z.open('source.sqlite') as f:actual=hashlib.file_digest(f,'sha256').hexdigest()
        from probe_causal_offspring_pilot import MEMBERS
        require(actual==MEMBERS['linux.sqlite'],'unchanged authoritative source snapshot')
    return r,sha(raw)

def main(archive,expected,review_path,output,cold_path=None,cold_sha=None):
    require(not output.exists() and output.parent.is_dir(),'new review output')
    r,digest=inspect_archive(archive,expected)
    require((cold_path is None)==(cold_sha is None),'paired optional cold receipt and hash')
    cold=None
    if cold_path is not None:
        require(hexsha(cold_sha) and cold_path.stat().st_size<=65536 and digest_file(cold_path)==cold_sha,'exact cold file')
        cold=json.loads(cold_path.read_bytes())
    review=json.loads(review_path.read_text(encoding='utf-8'))
    result=review_report(r,review,digest,cold)
    result.update(original_zip_sha256=expected,cold_file_sha256=cold_sha)
    dump(output,result)
    require(digest_file(archive)==expected,'original archive unchanged')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--archive',type=Path,required=True);p.add_argument('--sha256',required=True)
    p.add_argument('--review',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--cold',type=Path);p.add_argument('--cold-sha256')
    a=p.parse_args();main(a.archive,a.sha256,a.review,a.output,a.cold,a.cold_sha256)
