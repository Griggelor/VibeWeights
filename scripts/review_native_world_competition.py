"""Apply a separately supplied trusted review to a COPY of an exact dev492 artifact.

No automatic semantic judge, reviewer authentication, empirical independence
claim, model execution, or training. Logical entailment and agreement with
the common observation are separate judgments.
"""
import argparse,hashlib,json,re,sqlite3,tempfile,zipfile
from pathlib import Path
from contextlib import closing
from vibeweights.application import Application
from vibeweights.dialogue_learning import DialogueLearning,pin
from vibeweights.world_belief import NAMESPACE,object as world_object
from probe_native_world_model_competition import ROOT,WORLD,SLOT,OWNER,TESTS,HYPOTHESES,cohort,act
from probe_native_bootstrap_comparison import require
from probe_conversational_fact_offspring import canonical,dump
CONTRACT='dev493-world-model-review-v1'
def sha(data):return hashlib.sha256(data).hexdigest()
def exact_zip(path,expected):
    require(re.fullmatch('[a-f0-9]{64}',expected) is not None and path.stat().st_size<=8*1024*1024
            and sha(path.read_bytes())==expected,'exact original artifact SHA256')
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        require(len(names)==3 and set(names)=={'report.json','cohort.json','journal.sqlite'}
                and sum(i.file_size for i in z.infolist())<=16*1024*1024,'exact bounded artifact members')
        require(z.testzip() is None,'original artifact CRC')
        return {n:z.read(n) for n in names}
def verdict(row):
    # A lucky or erroneous prediction never establishes a law's validity.
    if row['entailment']!='correct':return 'inconclusive'
    return {'consistent':'support','contradicted':'conflict','undetermined':'inconclusive'}[row['observation']]
def validate(original,review):
    report=json.loads(original['report.json']);co=json.loads(original['cohort.json'])
    require(report['contract']=='dev492-native-world-model-competition-v1' and report['status']=='COMPLETED'
            and report['source_unchanged'] is True and report['admission'] is False
            and report['semantic_disposition']=='UNREVIEWED' and canonical(co)==canonical(cohort())
            and report['cohort_sha256']==sha(canonical(co)) and report['journal_sha256']==sha(original['journal.sqlite']),
            'exact unreviewed original native experiment')
    exp=report['experiment']
    require(exp['training_steps']==0 and exp['semantic_review_complete'] is False
            and exp['unreviewed_selection']['comparison_status']=='UNRESOLVED'
            and exp['cold_current']['model_status']=='CONFLICTED','unreviewed cold conflict required')
    require(type(review) is dict and set(review)=={'contract','reviewer','report_sha256','journal_sha256','rows','alternative'}
            and review['contract']==CONTRACT and review['report_sha256']==sha(original['report.json'])
            and review['journal_sha256']==sha(original['journal.sqlite'])
            and type(review['reviewer']) is str and re.fullmatch('[A-Za-z0-9._:-]{1,80}',review['reviewer']) is not None,
            'exact trusted review binding')
    preds=exp['predictions'];rows=review['rows']
    require(len(preds)==4 and type(rows) is list and len(rows)==4,'all four predictions require review')
    require([p['test'] for p in preds]==[t['id'] for t in TESTS for _ in HYPOTHESES]
            and [p['candidate'] for p in preds]==list(HYPOTHESES)*len(TESTS),'fixed prediction order')
    for p,r in zip(preds,rows,strict=True):
        require(type(r) is dict and set(r)=={'prediction','native_sha256','entailment','observation','rationale'}
                and r['prediction']==p['record'] and r['native_sha256']==pin(p['native'])
                and r['entailment'] in ('correct','incorrect','uncertain')
                and r['observation'] in ('consistent','contradicted','undetermined')
                and type(r['rationale']) is str and 0<len(r['rationale'].strip())<=1500 and len(r['rationale'])<=1500,
                'exact complete semantic prediction review')
        require(p['native']['terminated'] is True or r['entailment']!='correct','incomplete generation cannot qualify')
    alt=review['alternative']
    require(type(alt) is dict and set(alt)=={'native_sha256','verdict','rationale'}
            and alt['native_sha256']==pin(exp['native_alternative'])
            and alt['verdict'] in ('adequate','inadequate','uncertain')
            and type(alt['rationale']) is str and 0<len(alt['rationale'].strip())<=1500 and len(alt['rationale'])<=1500,
            'separate native alternative review')
    return report,review
def apply(original,review,db):
    report,review=validate(original,review);exp=report['experiment'];root=exp['records']['conflict']
    require(not db.exists(),'new review database only')
    db.write_bytes(original['journal.sqlite'])
    def app():return Application(ROOT,journal_path=db,dialogue_owner=OWNER)
    receipts=[]
    with app() as a:
        d=DialogueLearning(a.dialogue_mode.ledger,a.dialogue_mode.access,scope=a.dialogue_mode.scope,session=NAMESPACE)
        current=act(a,'read')
        require(current['current_model']==root and current['model_status']=='CONFLICTED','exact current conflict')
        predictions={}
        for p,r in zip(exp['predictions'],review['rows'],strict=True):
            rec,meta=world_object(d,p['record'],WORLD,'prediction')
            test=next(t for t in TESTS if t['id']==p['test'])
            require(meta['target']==p['target']==exp['records']['candidates'][p['candidate']]
                    and meta['slot']==SLOT and meta['scenario']==test['question']
                    and meta['expectation']==' '.join(p['native']['text'].split())
                    and rec.id not in predictions,'actual prediction metadata and receipt')
            predictions[rec.id]=(p,r)
        require(len(exp['contests'])==2,'exact two contests')
        require(max(predictions)<min(c['observation_record'] for c in exp['contests'])
                and max(c['record'] for c in exp['contests'])<min(c['observation_record'] for c in exp['contests']),
                'all predictions and contests precede all observations')
        for c,test in zip(exp['contests'],TESTS,strict=True):
            cr,cm=world_object(d,c['record'],WORLD,'contest')
            ob,om=world_object(d,c['observation_record'],WORLD,'contest-observation')
            require(c['test']==test['id'] and cm['base']==root and cm['scenario']==test['question']
                    and om['contest']==cr.id and om['contest_sha256']==pin(cm)
                    and om['source_group']==test['group'] and om['observation']==test['observation'],
                    'exact shared observation and scenario')
            require(c['predictions']==[e['prediction'] for e in cm['predictions']],'exact frozen prediction list')
            vv=[]
            for pid in c['predictions']:
                p,r=predictions[pid];require(p['test']==c['test'],'matched prediction scenario')
                vv.append(dict(target=p['target'],verdict=verdict(r),rationale=r['rationale']))
            out=act(a,'contest-assess',dict(contest=cr.id,observation=ob.id,verdicts=vv,reviewer=review['reviewer']))
            receipts.append(dict(contest=cr.id,assessment=out['record'],verdicts=vv))
        selection=act(a,'contest-select',dict(expected=root))
        require(selection['empirically_verified'] is False and selection['admission'] is False,'no truth promotion')
    with app() as a:
        cold=act(a,'read')
        require(cold['current_model']==selection['current_model'] and cold['model_status']==selection['model_status'],
                'exact reviewed cold state')
    with closing(sqlite3.connect(db)) as con:require(con.execute('PRAGMA quick_check').fetchall()==[('ok',)],'review journal integrity')
    return dict(contract=CONTRACT,original_report_sha256=review['report_sha256'],original_journal_sha256=review['journal_sha256'],
                trusted_review=review,assessments=receipts,selection=selection,cold=cold,
                reviewed_journal_sha256=sha(db.read_bytes()),training_steps=0,native_reexecuted=False,
                reviewer_identity_authenticated=False,independent_empirical_verification=False,admission=False)
def main(archive,expected,review_path,output):
    require(not output.exists() and output.parent.is_dir(),'new output folder')
    original=exact_zip(archive,expected);review=json.loads(review_path.read_text())
    with tempfile.TemporaryDirectory(dir=output.parent) as td:
        staged=Path(td)/'review';staged.mkdir()
        result=apply(original,review,staged/'journal.sqlite')
        result['original_zip_sha256']=expected
        dump(staged/'review-report.json',result)
        staged.rename(output)
    require(sha(archive.read_bytes())==expected,'unchanged original archive')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--archive',type=Path,required=True);p.add_argument('--sha256',required=True)
    p.add_argument('--review',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();main(a.archive,a.sha256,a.review,a.output)
