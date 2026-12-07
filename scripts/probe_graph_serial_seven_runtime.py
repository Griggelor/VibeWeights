"""Actual post-admission continuation with fresh cohort, rollback and cold restore."""
import json,shutil,sqlite3,tempfile,zipfile
from pathlib import Path
from contextlib import contextmanager
from vibeweights.coalition import Cooperation
from vibeweights.factory import digest
from vibeweights.qwen3_fragments import _hash
from vibeweights.serial_seven_admission import SevenAdmission,HEADS,OWNER
from vibeweights.serial_seven_runtime import SevenRuntime,plan,CONTRACT
from vibeweights.serial_persistent_runtime import _head_pin
from vibeweights.serial_second_readout import SecondSkillCandidate,MAX_CHILD_BYTES
from vibeweights.serial_second_peer import SecondSkillPeer
from vibeweights.serial_temporal_readout import TemporalCandidate
from vibeweights.serial_temporal_peer import TemporalSkillPeer,SELECTED
from vibeweights.social_serial import require,METRICS
from vibeweights.abi import ContractError
from probe_graph_serial_six_continuation import main,CHILD,SEAL
from probe_graph_serial_frozen_shortest_baseline import diagnose
from probe_graph_serial_shortest_ingress import restore_readback
from probe_graph_serial_seven_runtime_cohort import check,expected
from probe_graph_serial_seven_official_admission import refuse

ADMISSION='5685654b80707cd0826eee2ba0f18df53416a84152cc379f6424193e4989b05b'
SOURCE='6fab12a43d7ef6ebff8a4c6621a32927251c061137e29034a861e46c72bd35a3'
BINDING='6ac0a58032421b633283dc1428d7496f8f09a4452b2ad76bc5823420c3a6e5d6'
COHORT='881be51d6846063d08fc9190373b8e85bcbe30aa759ff244aeba2c577e01b0f6'
EXCLUDED='a76c0b13b16466678fe7ab57feda2d7390d64a0204bc3a4106030e05c21650bc'

def load(p):return json.loads(Path(p).read_text())

@contextmanager
def materials(a,prior,owners):
    app=prior.admission.view.app;child=temporal=None
    with tempfile.TemporaryDirectory(prefix='dev241-material-') as tmp:
        try:
            proof=load(a.qualification/'report.json');seal=load(a.staged/'sealed.json')
            child=SecondSkillCandidate(a.staged/'candidates'/proof['selected'],expected_sha256=CHILD,weight_budget_bytes=MAX_CHILD_BYTES)
            second=SecondSkillPeer('learned-second',child,proof,seal,expected_report_sha256=_hash(proof),expected_seal_sha256=SEAL)
            with zipfile.ZipFile(a.temporal_material_zip) as z:
                tseal=json.loads(z.read('staged/seal.json'))
                for name in ('manifest.json','weights.safetensors'):(Path(tmp)/name).write_bytes(z.read('staged/candidates/227001-trained/'+name))
            with zipfile.ZipFile(a.topology_evidence_zip) as z:tproof=json.loads(z.read('qualified/report.json'))
            temporal=TemporalCandidate(tmp,expected_sha256=SELECTED);new=TemporalSkillPeer(OWNER,temporal,tproof,tseal)
            size=app.prepare()['resident_bytes']+sum(t.numel()*t.element_size() for c in (child,temporal) for t in c.t.values());require(size==991072,'runtime actual owned weights')
            peers={**app._pop.cores,second.id:second,new.id:new};require({o:p.artifact_sha256 for o,p in peers.items()}==owners,'runtime exact materials')
            for p in peers.values():p.ready()
            yield peers
            for p in peers.values():p.ready()
        finally:
            app.release()
            if child is not None:child.t.clear()
            if temporal is not None:temporal.t.clear()

def run(a,prior,view):
    source=a.seven_admitted/'admitted.sqlite';require(digest(source)==SOURCE,'runtime exact admitted source')
    event=load(a.seven_admitted/'traces.json')['event'];proposal=event['proposal'];binding=load(a.seven_binding/'report.json');traces=load(a.seven_binding/'traces.json')
    require(_hash(binding)==BINDING and _hash(event)==ADMISSION,'runtime original actual authority')
    data=load(a.seven_runtime_cohort/'data.json');excluded=load(a.seven_runtime_cohort/'excluded.json');require(_hash(data)==COHORT and _hash(excluded)==EXCLUDED,'runtime preregistered cohort');check(data,excluded)
    host=Cooperation(source);host.db.execute('PRAGMA query_only=ON')
    rt=None;records=[]
    try:
        admission=SevenAdmission(host,view,proposal,binding,traces,expected_event_sha256=ADMISSION)
        authority=_hash(['dev241-explicit-continuation-v1',ADMISSION,COHORT]);verifier=_hash(['dev241-independent-cohort-verifier-v1',COHORT])
        grant=plan(admission,data,source_sha256=SOURCE,authority_sha256=authority,verifier_sha256=verifier);pin=_hash(grant);genesis=_hash([CONTRACT,pin,HEADS]);path=a.output/'runtime.sqlite'
        opts={'expected_grant_sha256':pin,'expected_for':expected}
        rt=SevenRuntime(path,admission,data,grant,expected_checkpoint_sha256=genesis,create=True,**opts)
        rows=data['practice']+data['held'];schedule=grant['schedule']
        with materials(a,prior,grant['owners']) as peers:
            first=schedule[0];payload=rows[0]['payload'];before=rt.checkpoint_sha256
            wrong=refuse(lambda:rt.run(peers,episode=first['episode'],payload=payload,expected_checkpoint_sha256='0'*64))
            rt.db.set_authorizer(lambda action,t,*args:sqlite3.SQLITE_DENY if action==sqlite3.SQLITE_UPDATE and t=='seven_checkpoint_v1' else sqlite3.SQLITE_OK)
            try:rollback=refuse(lambda:rt.run(peers,episode=first['episode'],payload=payload,expected_checkpoint_sha256=before))
            finally:rt.db.set_authorizer(None)
            require(rt.replay(genesis)[:2]==(0,genesis) and not rt.db.in_transaction,'runtime actual atomic rollback')
            for i in range(18):records.append(rt.run(peers,episode=schedule[i]['episode'],payload=rows[i]['payload'],expected_checkpoint_sha256=rt.checkpoint_sha256))
        practice=rt.checkpoint_sha256;practice_heads=dict(rt.heads);rt.close();rt=None
        require(admission.checkpoint()==ADMISSION,'runtime cold source after practice')
        wrong_cold=refuse(lambda:SevenRuntime(path,admission,data,grant,expected_checkpoint_sha256=genesis,**opts))
        rt=SevenRuntime(path,admission,data,grant,expected_checkpoint_sha256=practice,**opts)
        require(rt.count==18 and rt.heads==practice_heads,'runtime practice cold restore')
        with materials(a,prior,grant['owners']) as peers:
            for i in range(18,52):records.append(rt.run(peers,episode=schedule[i]['episode'],payload=rows[i]['payload'],expected_checkpoint_sha256=rt.checkpoint_sha256))
        final=rt.checkpoint_sha256;heads=dict(rt.heads);rt.close();rt=None
        require(admission.checkpoint()==ADMISSION,'runtime final cold admission')
        rt=SevenRuntime(path,admission,data,grant,expected_checkpoint_sha256=final,**opts)
        require(rt.count==52 and rt.heads==heads==practice_heads,'runtime final cold replay')
        require(rt.db.execute('PRAGMA quick_check').fetchall()==[('ok',)],'runtime sqlite integrity')
        by={};held=records[18:];steps=[r['update'] for r in records if r['update'] is not None]
        for family in ('21','22','23','24','26','opaque'):
            rr=[r for r,x in zip(held,data['held']) if x['family']==family];by[family]={'cases':len(rr),'correct':sum(r['correct'] for r in rr),'new_natural':sum(OWNER in r['selection']['self_activated'] for r in rr),'new_necessary':sum(r['causal']['participation'].get(OWNER)==1. for r in rr),'new_independent':sum(r['causal']['independent'].get(OWNER,False) for r in rr),'native_forwards':sum(r['actual']['native_forwards'] for r in rr)}
        gates={'wrong_checkpoint_refused':wrong,'actual_atomic_rollback':rollback,'wrong_cold_checkpoint_refused':wrong_cold,'actual_52_committed':rt.count==52,'practice_cold_restore':True,'final_cold_replay':True,'actual_eight_steps':len(steps)==8 and heads[OWNER,''][1]==62,'old_48_heads_exact':all(heads[k]==v for k,v in admission.bases.items() if k!=(OWNER,'')),'held_frozen':all(r['update'] is None and not r['selection']['shot_ids'] for r in held),'admitted_source_unchanged':digest(source)==SOURCE,'sqlite_integrity':True}
        science={'held_all_correct':all(r['correct'] for r in held),'new_natural_causal':all(by['26'][k]==14 for k in ('correct','new_natural','new_necessary','new_independent')),'old_retention':all(by[k]['correct']==4 and by[k]['new_natural']==0 for k in ('21','22','23','24')),'opaque_zero_native':by['opaque']['correct']==4 and by['opaque']['native_forwards']==0}
        require(all(gates.values()),'runtime technical gates')
        result={'contract':'dev241-actual-persistent-seven-runtime-v1','status':'COMPLETED','technical_pass':True,'scientific_pass':all(science.values()),'gates':gates,'scientific':science,'actual_population_episodes':52,'actual_head_updates':len(steps),'actual_native_forwards':sum(r['actual']['native_forwards'] for r in records),'actual_interventions':sum(r['actual']['subsets'] for r in records),'actual_transfers':sum(len(a['workspace']['consumed']) for r in records for a in r['attempts']),'aborted_native_attempts':1,'held':by,'grant_sha256':pin,'practice_checkpoint_sha256':practice,'final_checkpoint_sha256':final,'initial_heads_sha256':HEADS,'final_heads_sha256':_head_pin(heads),'source_database_sha256':SOURCE,'journal_sha256':digest(path),'records_sha256':_hash(records),'scope':'versioned persistent sidecar journal bound to actual admission; legacy receipt table unchanged','weight_bytes':991072}
        return result,{'grant':grant,'records':records,'final_heads':[[o,p,list(w),n,h,a] for (o,p),(w,n,h,a) in sorted(heads.items())]}
    finally:
        if rt is not None:rt.close()
        host.close()

if __name__=='__main__':main(readback=lambda a,p,d:restore_readback(a,p,d,after=lambda a,p,c,t,r:diagnose(a,p,c,t,r,cold_after=run)))
