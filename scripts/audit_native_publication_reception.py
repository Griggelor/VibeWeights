"""Read-only exact native dev596/dev602 evidence and chronological replay."""
import argparse,hashlib,json,sqlite3,tempfile,zipfile
from pathlib import Path
from vibeweights.dialogue_learning import pin,require
from vibeweights.qwen3_fragments import _hash
from vibeweights.social_publication_replay import audit as publication_replay
from vibeweights.social_reception_replay import audit as reception_replay
import cohort_context_publication as publication
import cohort_private_observation_reception as reception

PINS={
596:('2284f63afbbc650e0283d11aad0c26ac6cdc4282bc3a1cf34fd11bfc951a6d91','7fe8c9814d723b0e801f34ea6ed1e0ea01afeb652b5bcb11807701032d74ee9f','0f09a6bde77d60883972fe634a3a75c60919c3578da164f23d69c729d128e562'),
602:('efd6bb7cc25cff9578ae25b51d8e80179bc73daf28a5bfdcbf14b312e4fe8661','1f5c8511ee7b4e976e77579b1aa1f66348e2a4689b189a5cee0afce7252fb5c1','f809d0f8e1aa663b3fd1fceef3718c315534734e8acf0301966dc2c1fa76e347')}
def sha(v):return hashlib.sha256(v).hexdigest()
def audit(dev,path):
    a,b,c=PINS[dev];require(sha(path.read_bytes())==a,'exact original archive')
    mod=publication if dev==596 else reception
    with zipfile.ZipFile(path) as z,tempfile.TemporaryDirectory() as td:
        rb=z.read('report.json');cb=z.read('cold.json')
        require((sha(rb),sha(cb))==(b,c),'exact original reports')
        r=json.loads(rb);cold=json.loads(cb)
        require(r['status']=='COMPLETED' and cold['cold_exact'] and cold['report_sha256']==b
            and not cold['native_outputs_regenerated'] and not r['admission'] and r['held_heads_frozen']
            and r['native_core_training_steps']==0,'original completed historical readback')
        require(r['cohort']==mod.cohort() and pin(r['cohort'])==r['cohort_sha256'],'exact original cohort')
        if dev==596:
            m=z.read('material/report.json')
            require(sha(m)==r['material_report_sha256'] and sha(z.read('material/specialist.safetensors'))==json.loads(m)['child_weight_file_sha256'],'exact original specialist')
        else:
            require(r['source']['state_sha256']=='d4d1de496bc82b45863554640a2f6ee89b01f03213d24c3de36a16c2c6ca64e2','exact frozen source')
            rows=[q for split in ('practice','held') for q in r['cohort'][split]]
            require(r['private_input_pins']=={k:pin({q['question']:q['private_observations'][k] for q in rows}) for k in mod.OWNERS},'exact original private exposure')
        p=Path(td)/'episodes.sqlite';p.write_bytes(z.read('episodes.sqlite'))
        rows={x['receipt']['episode']:x['receipt'] for split in ('practice','held') for x in r[split]}
        with sqlite3.connect(p.as_uri()+'?mode=ro',uri=True) as db:
            require(db.execute('PRAGMA quick_check').fetchall()==[('ok',)],'intact original journal')
            stored=db.execute('SELECT episode,spec_sha,receipt,receipt_sha FROM social_episodes_v1').fetchall()
            require(len(stored)==len(rows),'complete original journal')
            for ep,spec,raw,h in stored:
                v=json.loads(raw);require(_hash(v)==h and v['spec_sha256']==spec and rows[ep]=={**v,'historical':False},'exact original receipt')
            sessions={v['session'] for v in rows.values()};require(len(sessions)==1,'one original session')
            session=sessions.pop()
            replay=publication_replay(db,session) if dev==596 else reception_replay(db,session,portable_scores=True)
            require(replay['final_heads']==r['heads_before_held'] and replay['native_calls']==r['native_calls'],'exact numerical historical replay')
            if dev==602:
                require({**{k:v for k,v in replay.items() if k in r['replay']},'contract':r['replay']['contract']}==r['replay'],
                    'original chronological material replay, separate portable score profile')
        native=output=prefix=0
        for split in ('practice','held'):
            for q,x in zip(r['cohort'][split],r[split],strict=True):
                v=x['receipt'];nt=v['native_text']
                require(v['episode']==q['id'] and v['payload']==q['question'] and mod.readout(q,v)==x['readout'],'original independent response readout')
                if split=='held':
                    require(not v['updates'] and not nt['communication' if dev==596 else 'reception']['updates'],'frozen held')
                if dev==596:actual=list(v['contributions'].values())
                else:
                    ex=nt['exchange'];actual=[*ex['initial'].values(),*(a for w in ex['variants'].values() for a in w.values())]
                    for owner,e in nt['reception']['evidence'].items():
                        require(e['assessments']=={arm:mod.assess(q,{**v['contributions'],owner:ex['variants'][owner][arm]}) for arm in ('with','without')},'independent conditional group judgments')
                require(len(actual)==v['core_calls'] and sum(len(y['tokens']) for y in actual)==nt['actual_output_tokens']
                    and sum(y['prefix_tokens'] for y in actual)==nt['actual_prefix_tokens'],'exact actual native work')
                native+=len(actual);output+=sum(len(y['tokens']) for y in actual);prefix+=sum(y['prefix_tokens'] for y in actual)
        require(native==r['native_calls']==(32 if dev==596 else 48) and mod.totals(r['held'])==r['totals'],'original aggregate')
        if dev==596:require(replay['updates']==r['publication_updates']==16,'original publication updates')
        else:require(replay['updates']==1 and mod.totals(r['practice'])==r['practice_totals'],'original individual reception update')
        return dict(dev=dev,archive=a,report=b,cold=c,totals=r['totals'],practice_totals=r.get('practice_totals'),
            native_calls=native,output_tokens=output,prefix_tokens=prefix,replay=replay,
            original_gate_changed=False,native_regeneration=False,admission=False)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('directory',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.write_text(json.dumps([audit(n,a.directory/f'dev{n}-original.zip') for n in PINS],sort_keys=True,indent=2,allow_nan=False)+'\n',encoding='utf-8')
