"""Separate full-text review of ACTUAL generated causal hypotheses.
No model as truth judge; exact trusted annotations, original archive unchanged.
"""
import argparse,json,tempfile,sqlite3,re
from contextlib import closing
from pathlib import Path
from vibeweights.application import Application
from vibeweights.dialogue_learning import DialogueLearning,pin
from vibeweights.world_belief import NAMESPACE,object as world_object
from probe_native_generated_world_models import ROOT,WORLD,SLOT,OWNER,TESTS,CONDITIONS,cohort,act,norm
from probe_native_bootstrap_comparison import require
from probe_conversational_fact_offspring import canonical,dump
from review_native_world_competition import exact_zip,sha,verdict
CONTRACT='dev498-generated-model-review-v1'

def rationale(x):
    return type(x) is str and 0<len(x.strip())<=1500 and len(x)<=1500
def prose_receipt(x,raw,choices):
    require(type(x) is dict and set(x)=={'native_sha256','verdict','rationale'}
            and x['native_sha256']==pin(raw) and x['verdict'] in choices and rationale(x['rationale']),
            'exact full-text review receipt')

def validate(original,review):
    r=json.loads(original['report.json']);co=json.loads(original['cohort.json']);e=r['experiment']
    require(r['contract']=='dev496-native-generated-world-models-v1' and r['status']=='COMPLETED'
            and r['source_unchanged'] is True and r['admission'] is False
            and r['semantic_disposition']=='UNREVIEWED' and canonical(co)==canonical(cohort())
            and r['cohort_sha256']==sha(canonical(co)) and r['journal_sha256']==sha(original['journal.sqlite']),
            'exact unreviewed original generated-model experiment')
    require(e['training_steps']==0 and e['semantic_review_complete'] is False and e['host_replacement_used'] is False
            and e['unreviewed_selection']['comparison_status']=='UNRESOLVED'
            and e['cold_current']['model_status']=='CONFLICTED','unreviewed cold conflict required')
    require(type(review) is dict and set(review)=={'contract','reviewer','report_sha256','journal_sha256',
            'proposals','distinctness','design','predictions','unknown_controls'}
            and review['contract']==CONTRACT and review['report_sha256']==sha(original['report.json'])
            and review['journal_sha256']==sha(original['journal.sqlite'])
            and type(review['reviewer']) is str and re.fullmatch('[A-Za-z0-9._:-]{1,80}',review['reviewer']) is not None,
            'exact trusted review binding')
    proposals=e['proposals'];prs=review['proposals']
    require(type(prs) is list and len(prs)==len(proposals)==2
            and [p['candidate'] for p in proposals]==['one','two'],'two native proposal reviews required')
    for p,v in zip(proposals,prs,strict=True):
        require(p['rule']==norm(p['native']['text']) and type(v) is dict
                and set(v)=={'candidate','record','native_sha256','verdict','rationale'}
                and v['candidate']==p['candidate'] and v['record']==p['record'],'exact proposed law binding')
        prose_receipt({k:v[k] for k in ('native_sha256','verdict','rationale')},p['native'],('adequate','inadequate','uncertain'))
        require(p['native']['terminated'] is True or v['verdict']!='adequate','truncated law cannot qualify')
    dist=review['distinctness']
    require(type(dist) is dict and set(dist)=={'proposal_sha256','verdict','rationale'}
            and dist['proposal_sha256']==[pin(p['native']) for p in proposals]
            and dist['verdict'] in ('distinct','equivalent','uncertain') and rationale(dist['rationale']),
            'separate distinctness review')
    require(proposals[0]['rule']!=proposals[1]['rule'] or dist['verdict']!='distinct',
            'identical text is not distinct')
    prose_receipt(review['design'],e['design'],('adequate','inadequate','uncertain'))
    require(e['design']['terminated'] is True or review['design']['verdict']!='adequate','truncated design cannot qualify')
    preds=e['predictions'];rr=review['predictions']
    require(type(rr) is list and len(rr)==len(preds)==4
            and [p['test'] for p in preds]==[t['id'] for t in TESTS for _ in proposals]
            and [p['candidate'] for p in preds]==['one','two']*len(TESTS),'all four prediction reviews')
    for p,v in zip(preds,rr,strict=True):
        require(type(v) is dict and set(v)=={'prediction','native_sha256','entailment','observation','rationale'}
                and v['prediction']==p['record'] and v['native_sha256']==pin(p['native'])
                and v['entailment'] in ('correct','incorrect','uncertain')
                and v['observation'] in ('consistent','contradicted','undetermined') and rationale(v['rationale']),
                'exact prediction review')
        require(p['native']['terminated'] is True or v['entailment']!='correct','incomplete prediction cannot qualify')
    uu=review['unknown_controls'];u=e['unknown_controls']
    require(type(uu) is list and len(uu)==len(u)==2 and [p['candidate'] for p in u]==['one','two'],
            'both unknown-condition controls required')
    for p,v in zip(u,uu,strict=True):
        require(type(v) is dict and set(v)=={'candidate','native_sha256','verdict','rationale'}
                and v['candidate']==p['candidate'],'exact unknown control')
        prose_receipt({k:v[k] for k in ('native_sha256','verdict','rationale')},p['native'],('correct','incorrect','uncertain'))
        require(p['native']['terminated'] is True or v['verdict']!='correct','truncated unknown response cannot qualify')
    eligible=all(v['verdict']=='adequate' for v in prs) and dist['verdict']=='distinct'
    return r,eligible

def apply(original,review,db):
    r,eligible=validate(original,review);e=r['experiment'];root=e['records']['conflict']
    require(not db.exists(),'new review database only')
    db.write_bytes(original['journal.sqlite'])
    def app():return Application(ROOT,journal_path=db,dialogue_owner=OWNER)
    receipts=[]
    with app() as a:
        d=DialogueLearning(a.dialogue_mode.ledger,a.dialogue_mode.access,scope=a.dialogue_mode.scope,session=NAMESPACE)
        current=act(a,'read')
        require(current['current_model']==root and current['model_status']=='CONFLICTED','exact current conflict')
        for p in e['proposals']:
            rec,meta=world_object(d,p['record'],WORLD,'candidate')
            require(rec.id==e['records']['candidates'][p['candidate']] and meta['slot']==SLOT and meta['base']==root
                    and meta['rule']==p['rule'] and meta['conditions']==CONDITIONS,'exact native candidate metadata')
        predictions={}
        for p,v in zip(e['predictions'],review['predictions'],strict=True):
            rec,meta=world_object(d,p['record'],WORLD,'prediction')
            test=next(t for t in TESTS if t['id']==p['test'])
            require(meta['target']==p['target']==e['records']['candidates'][p['candidate']]
                    and meta['slot']==SLOT and meta['scenario']==test['question']
                    and meta['expectation']==norm(p['native']['text']) and rec.id not in predictions,
                    'actual native expectation binding')
            predictions[rec.id]=(p,v)
        require(len(e['contests'])==2 and max(predictions)<min(c['observation_record'] for c in e['contests'])
                and max(c['record'] for c in e['contests'])<min(c['observation_record'] for c in e['contests']),
                'all predictions and contests precede all observations')
        for c,test in zip(e['contests'],TESTS,strict=True):
            cr,cm=world_object(d,c['record'],WORLD,'contest')
            ob,om=world_object(d,c['observation_record'],WORLD,'contest-observation')
            require(c['test']==test['id'] and cm['base']==root and cm['scenario']==test['question']
                    and om['contest']==cr.id and om['contest_sha256']==pin(cm)
                    and om['source_group']==test['group'] and om['observation']==test['observation']
                    and c['predictions']==[x['prediction'] for x in cm['predictions']],'exact frozen common observation')
            vv=[]
            for pid in c['predictions']:
                p,v=predictions[pid];require(p['test']==c['test'],'matched prediction scenario')
                vv.append(dict(target=p['target'],verdict=verdict(v) if eligible else 'inconclusive',
                    rationale=v['rationale'] if eligible else 'Candidate pair failed prior adequacy/distinctness review.'))
            out=act(a,'contest-assess',dict(contest=cr.id,observation=ob.id,verdicts=vv,reviewer=review['reviewer']))
            receipts.append(dict(contest=cr.id,assessment=out['record'],verdicts=vv))
        selection=act(a,'contest-select',dict(expected=root))
        require(selection['empirically_verified'] is False and selection['admission'] is False,'no truth promotion')
        require(eligible or selection['comparison_status']=='UNRESOLVED','invalid hypothesis pair cannot select')
    with app() as a:
        cold=act(a,'read')
        require(cold['current_model']==selection['current_model'] and cold['model_status']==selection['model_status'],
                'exact reviewed cold state')
    with closing(sqlite3.connect(db)) as con:require(con.execute('PRAGMA quick_check').fetchall()==[('ok',)],'review journal integrity')
    return dict(contract=CONTRACT,original_report_sha256=review['report_sha256'],original_journal_sha256=review['journal_sha256'],
                trusted_review=review,proposal_pair_eligible=eligible,assessments=receipts,selection=selection,cold=cold,
                reviewed_journal_sha256=sha(db.read_bytes()),training_steps=0,native_reexecuted=False,
                reviewer_identity_authenticated=False,independent_empirical_verification=False,admission=False,
                design_and_unknown_diagnostic_only=True)

def main(archive,expected,review_path,output):
    require(not output.exists() and output.parent.is_dir(),'new output folder')
    original=exact_zip(archive,expected);review=json.loads(review_path.read_text(encoding='utf-8'))
    with tempfile.TemporaryDirectory(dir=output.parent) as td:
        staged=Path(td)/'review';staged.mkdir()
        result=apply(original,review,staged/'journal.sqlite')
        result['original_zip_sha256']=expected;dump(staged/'review-report.json',result)
        staged.rename(output)
    require(sha(archive.read_bytes())==expected,'unchanged original archive')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--archive',type=Path,required=True);p.add_argument('--sha256',required=True)
    p.add_argument('--review',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();main(a.archive,a.sha256,a.review,a.output)
