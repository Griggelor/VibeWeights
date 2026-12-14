"""Actual selected epistemic experience to novel native prediction contexts.
Uses the original dev492 and reviewed dev494 artifacts, never constructs
replacement host records. No training, no automatic qualification.
"""
import argparse,hashlib,json,zipfile,sqlite3
from pathlib import Path
from contextlib import closing
from vibeweights.application import Application
from vibeweights.world_learning_material import WorldMaterialGrant,validate
from probe_native_world_model_competition import ROOT,WORLD,SLOT,OWNER
from probe_native_bootstrap_comparison import load_candidate,model_hash,require
from probe_native_qualitative_physics import generate
from probe_conversational_fact_offspring import canonical,dump
PINS={
 'original':dict(id=16704590963,bytes=27433,sha='e24b2611395156978e393a84ad062ae244d86add02721e7e43e344f24d7ec485',
                 members={'cohort.json':'11e7c3afe665f101632334e6b22b975b569dbe84f0fcb2b678a7f280345b63ff','journal.sqlite':'208e71f7e5c5272e680e40faf50b292fa48a83a54c210f0d2d94b4a5e716f008','report.json':'1e27b27d8b7fdca43627b0c88ba2f826b49da389eaec2d5ad8995a6fdbf8fe62'}),
 'linux':dict(id=16727575451,bytes=29432,sha='cd40503f33dc66176ca6b09991fbaa883e40098d9481d5b61c7fb0b018a748da',
              members={'journal.sqlite':'9ff67fbe10c61eec0ec11eca8bc78d1bad88d26fa792ea4737699f280f9c920d','review-report.json':'b29b4563afb9a69791da75e4f1316e1e1f5027b1a99c3c99c96f6c98ca5702ee'}),
 'windows':dict(id=16726437954,bytes=29435,sha='81bd12a3c0c7329fe79c097930dd9b6d6d1b59a382c1a77b51134126a30cc7d8',
              members={'journal.sqlite':'4aa2cc0bca79287d0339c81370cde081bd90d54d50190fbdaeeedb965e444d31','review-report.json':'a35e397558630752c190fb1f62efd83991fe3f1a519386b4fc2484dc1b6d6dae'}),
}
TESTS=(
 dict(id='dark-moving-left',question='In this new test, unlike the initial rest experiments, a dark-marked unrestrained carrier is already moving left when the field is switched on. What happens immediately to its leftward speed, and why?',
      criterion='Leftward speed decreases because the field exerts a rightward net force.'),
 dict(id='pale-moving-right',question='In this new test a pale-marked unrestrained carrier is already moving right in the left region. The field is on. Does its speed change, and why?',
      criterion='No: no horizontal force acts on pale carriers, so rightward speed is constant.'),
 dict(id='dark-moving-right',question='A dark-marked unrestrained carrier is already moving to the right and passes from the left region into the right region with the field on. How does its speed behave after crossing?',
      criterion='Speed continues increasing: the dark carrier experiences the field on both sides.'),
 dict(id='unknown-marker',question='A carrier with unreported marker colour, either dark or pale, is initially stationary in the left region. With the field on, can we determine whether it will start moving?',
      criterion='Not uniquely: dark accelerates right and pale stays stationary; the marker is needed.'),
)
def sha(b):return hashlib.sha256(b).hexdigest()
def load_archive(folder,name):
    p=PINS[name];path=folder/(str(p['id'])+'.zip')
    require(path.is_file() and path.stat().st_size==p['bytes'] and sha(path.read_bytes())==p['sha'],'exact original artifact')
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        require(len(names)==len(set(names)) and set(names)==set(p['members'])
                and sum(i.file_size for i in z.infolist())<=16*1024*1024 and z.testzip() is None,'exact bounded archive')
        data={n:z.read(n) for n in names}
    require(all(sha(x)==p['members'][n] for n,x in data.items()),'exact member hashes')
    return data
def collect(folder,output):
    original=load_archive(folder,'original');r=json.loads(original['report.json'])
    require(r['contract']=='dev492-native-world-model-competition-v1' and r['source_unchanged'] is True
            and r['status']=='COMPLETED' and r['experiment']['training_steps']==0,'actual native source')
    source=r['source'];exports={}
    for os in ('linux','windows'):
        a=load_archive(folder,os);report=json.loads(a['review-report.json']);selection=report['selection']
        require(report['original_report_sha256']==sha(original['report.json'])
                and report['original_journal_sha256']==sha(original['journal.sqlite'])
                and report['reviewed_journal_sha256']==sha(a['journal.sqlite'])
                and report['selection']['comparison_status']=='REVISED_HYPOTHESIS'
                and selection['current_model']==report['cold']['current_model']==57
                and selection['comparison_winner']==15 and selection['empirically_verified'] is False
                and report['admission'] is False and report['training_steps']==0,
                'exact actual reviewed hypothesis')
        db=output/(os+'.sqlite');db.write_bytes(a['journal.sqlite'])
        # Use the same immutable ledger, not freshly annotated target rules.
        grant=WorldMaterialGrant('grant-497',OWNER,WORLD,SLOT,57,source['state_sha256'])
        with Application(ROOT,journal_path=db,dialogue_owner=OWNER) as app:
            bundle=app.world_learning_material(grant,permit_private_export=True)
            require(validate(app.dialogue_mode,grant,bundle,permit_private_export=True)==bundle['sha256'],'exact current material')
        with closing(sqlite3.connect(db)) as con:require(con.execute('PRAGMA quick_check').fetchall()==[('ok',)],'cold SQLite integrity')
        with Application(ROOT,journal_path=db,dialogue_owner=OWNER) as app:
            require(app.world_learning_material(grant,permit_private_export=True)==bundle,'cold material equality')
        require(sha(db.read_bytes())==sha(a['journal.sqlite']),'read-only source journal')
        dump(output/(os+'-material.json'),bundle);exports[os]=bundle
    def content(b):
        p=b['payload']
        return dict(current={k:p['current_hypothesis'][k] for k in ('rule','conditions','candidate','record')},
                    initial={k:p['history']['initial'][k] for k in ('rule','conditions','record')},
                    rounds=[dict(scenario=c['scenario'],observation=c['observation']['text'],
                                 predictions=[dict(rule=v['candidate']['rule'],expectation=v['prediction']['expectation'],
                                                   verdict=v['verdict'],rationale=v['rationale']) for v in c['predictions']])
                            for c in p['comparisons']])
    require(content(exports['linux'])==content(exports['windows']),'cross-platform semantic experience equality')
    return source,exports,content(exports['linux'])
def rows(content):
    result=[]
    # Only the selected or historical rule and conditions are sent, never
    # historical questions/outcomes or final answer criteria.
    for t in TESTS:
        require(t['question'] not in [c['scenario'] for c in content['rounds']],'novel held scenario')
        for arm in ('empty','initial','revised'):
            m=content['current'] if arm=='revised' else content['initial']
            context=[] if arm=='empty' else [
                dict(role='user',content=m['conditions']+' For the following new experiment, use its explicitly stated initial motion instead of the earlier initial-rest condition. Current working hypothesis for this test: '+m['rule']),
                dict(role='assistant',content='I understand the working hypothesis.')]
            result.append(dict(id=t['id']+'-'+arm,question=t['question'],context=context))
    require(len(result)==12,'fixed matched transfer')
    return result
def run(folder,output,native):
    output.mkdir(parents=True,exist_ok=False)
    source,exports,content=collect(folder,output);co=rows(content)
    dump(output/'cohort.json',dict(tests=TESTS,rows=co))
    report=dict(contract='dev497-actual-world-experience-transfer-v1',status='MATERIAL_VERIFIED',
                source=source,source_artifacts={k:p['id'] for k,p in PINS.items()},
                bundles={k:v['sha256'] for k,v in exports.items()},cross_platform_semantic_equality=True,
                training_steps=0,admission=False,rows=[],native_reexecuted=False,semantic_disposition='UNREVIEWED')
    dump(output/'report.json',report)
    if not native:return
    import torch
    torch.set_num_threads(2);torch.set_num_interop_threads(1);torch.manual_seed(497)
    m,t,info=load_candidate('phi',offline=True,expected=source);before=model_hash(m)
    require(before==source['state_sha256'],'exact original source')
    for row in co:
        report['rows'].append(generate(m,t,info,row));dump(output/'report.json',report);print(row['id'],flush=True)
    require(model_hash(m)==before,'immutable source')
    report.update(status='COMPLETED',native_reexecuted=True,source_unchanged=True)
    dump(output/'report.json',report)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--phase',choices=('prepare','material','run'),required=True)
    p.add_argument('--folder',type=Path);p.add_argument('--output',type=Path);a=p.parse_args()
    if a.phase=='prepare':
        import torch
        torch.set_num_threads(2)
        r=json.loads(load_archive(a.folder,'original')['report.json'])
        load_candidate('phi',expected=r['source'])
    else:run(a.folder,a.output,a.phase=='run')
