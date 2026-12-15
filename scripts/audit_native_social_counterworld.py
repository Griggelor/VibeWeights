"""Original dev606/611 archives: exact material and response evidence, no fitting."""
import argparse,hashlib,json,sqlite3,tempfile,zipfile
from pathlib import Path
from vibeweights.dialogue_learning import pin,require
from vibeweights.qwen3_fragments import _hash
from vibeweights.social_publication_replay import audit as publication_replay
from vibeweights.social_reception_replay import audit as reception_replay
import cohort_stratified_publication as pub
import cohort_paired_observation_reception as recv

PINS={
606:('2250c5346ec0b52c09689006e5160c05edf21327d3d1a3fd11f862b9d1ebe756','b87325f9ccabf7ee5d52e7b0c450d76cf84befa26f281b92bfbe0fdb949ac61f','ba2ec01dc7da1499b52d977a90566bf5a23dc22744061d6345719d422ef9663d'),
611:('7f7392746b99715dd3b77bdb0155540adce9df5c87096bc3a37d837641e3ec3c','93e80a92ca2813427f5708cd6e00103e96fbd2fa8890793e6deb72181c39d59e','42fc7e407b38689d5de4e702257e5705ec98991d79044c61bd3496c9f7f7250d')}
def sha(v):return hashlib.sha256(v).hexdigest()
def audit(dev,path):
    a,b,c=PINS[dev];require(sha(path.read_bytes())==a,'exact original archive')
    ispub=dev==606;mod=pub if ispub else recv
    with zipfile.ZipFile(path) as z,tempfile.TemporaryDirectory() as td:
        rb=z.read('report.json');cb=z.read('cold.json')
        require((sha(rb),sha(cb))==(b,c),'exact original reports')
        r=json.loads(rb);cold=json.loads(cb)
        require(r['status']=='COMPLETED' and cold['cold_exact'] and cold['report_sha256']==b
            and not cold['native_outputs_regenerated'] and not r['admission'] and r['held_heads_frozen']
            and r['native_core_training_steps']==0,'completed original historical readback')
        if ispub:
            tasks=mod.cohort();require(r['cohort']==tasks and pin(tasks)==r['cohort_sha256'],'exact original cohort')
            m=z.read('material/report.json')
            require(sha(m)==r['material_report_sha256'] and sha(z.read('material/specialist.safetensors'))==json.loads(m)['child_weight_file_sha256'],'exact original specialist')
            arms=r['arms'];names=mod.POLICIES
        else:
            tasks={k:mod.cohort(k) for k in mod.WORLDS}
            require(r['cohorts']==tasks and pin(tasks)==r['cohort_sha256']
                and r['source']['state_sha256']=='d4d1de496bc82b45863554640a2f6ee89b01f03213d24c3de36a16c2c6ca64e2','exact original cohort/source')
            arms=r['worlds'];names=mod.WORLDS
        require(set(arms)==set(names),'complete original comparison')
        reviews={};native=output=prefix=0
        for k in names:
            v=arms[k];qs=tasks if ispub else tasks[k]
            if not ispub:
                require(v['private_input_pins']=={o:pin({q['question']:q['private_observations'][o] for split in ('practice','held') for q in qs[split]}) for o in mod.OWNERS},'exact original private exposure')
            p=Path(td)/(k+'.sqlite');p.write_bytes(z.read(k+'.sqlite'))
            rows={x['receipt']['episode']:x['receipt'] for split in ('practice','held') for x in v[split]}
            with sqlite3.connect(p.as_uri()+'?mode=ro',uri=True) as db:
                require(db.execute('PRAGMA quick_check').fetchall()==[('ok',)],'intact original journal')
                stored=db.execute('SELECT episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1').fetchall()
                require(len(stored)==len(rows),'complete original journal')
                for ep,spec,raw,h in stored:
                    x=json.loads(raw);require(_hash(x)==h and x['spec_sha256']==spec and rows[ep]=={**x,'historical':False},'exact original receipt')
                sessions={x['session'] for x in rows.values()};require(len(sessions)==1,'one original session')
                session=sessions.pop()
                replay=publication_replay(db,session) if ispub else reception_replay(db,session,portable_scores=True)
                comparable=replay if ispub else {**{f:y for f,y in replay.items() if f in v['replay']},'contract':v['replay']['contract']}
                require(comparable==v['replay'] and replay['final_heads']==v['heads_before_held'],'exact original material and chronology')
            reviews[k]=replay
            for split in ('practice','held'):
                for index,(q,x) in enumerate(zip(qs[split],v[split],strict=True)):
                    y=x['receipt'];nt=y['native_text']
                    require(y['episode']==q['id'] and y['payload']==q['question'] and mod.readout(q,y)==x['readout'],'exact original response readout')
                    if split=='held':require(not y['updates'] and not nt['communication' if ispub else 'reception']['updates'],'frozen held')
                    if ispub:
                        actual=list(y['contributions'].values())
                        require(y['contributions']==arms['sgd'][split][index]['receipt']['contributions'],'matched native proposals')
                    else:
                        ex=nt['exchange'];actual=[*ex['initial'].values(),*(a for w in ex['variants'].values() for a in w.values())]
                        for owner,e in nt['reception']['evidence'].items():
                            require(e['assessments']=={arm:mod.assess(q,{**y['contributions'],owner:ex['variants'][owner][arm]}) for arm in ('with','without')},'independent conditional group judgments')
                            require(e['individual_assessments']=={arm:mod.assess(q,{owner:ex['variants'][owner][arm]}) for arm in ('with','without')},'independent individual judgments')
                    require(len(actual)==y['core_calls'] and sum(len(t['tokens']) for t in actual)==nt['actual_output_tokens']
                        and sum(t['prefix_tokens'] for t in actual)==nt['actual_prefix_tokens'],'exact native work')
                    native+=len(actual);output+=sum(len(t['tokens']) for t in actual);prefix+=sum(t['prefix_tokens'] for t in actual)
            if ispub:require(mod.totals(v['held'])==v['totals'],'exact held policy aggregate')
        if not ispub:require({s:mod.summarize(arms,s) for s in ('practice','held')}==r['totals'],'exact paired aggregate')
        require(native==r['native_calls']==(64 if ispub else 96),'exact total native work')
        return dict(dev=dev,archive=a,report=b,cold=c,replays=reviews,native_calls=native,output_tokens=output,prefix_tokens=prefix,
            totals={k:v['totals'] for k,v in arms.items()} if ispub else r['totals'],
            native_regeneration=False,semantic_truth_independently_proven=False,admission=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('directory',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.write_text(json.dumps([audit(n,a.directory/f'dev{n}.zip') for n in PINS],sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
