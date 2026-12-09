"""Bounded post-admission continuation, immutable admitted source + atomic sidecar.

The sidecar is a versioned population journal, not a rewrite of legacy
social_episodes_v1. A separate exact execution grant is mandatory. No
material mutation, semantic router, or generalized production scheduler.
"""
import json,math,sqlite3
from itertools import combinations
from pathlib import Path
from .factory import digest
from .qwen3_fragments import _hash,_hex
from .serial_seven_admission import SevenAdmission,CURRENT,HEADS,OWNER
from .serial_persistent_runtime import _head_pin
from .serial_perception_migration import encode
from .serial_seven_local_learning import select,step
from .serial_seven_social_experiment import causal,oracle_for
from .serial_seven_frozen_diagnostic import execute_selected,BUDGET
from .social_serial import require,METRICS,ZERO
from .social_serial_consent import verify_decisions

CONTRACT='serial-seven-persistent-continuation-v1'
STEP='serial-seven-persistent-activation-step-v1'
SCHEMA=("CREATE TABLE seven_grant_v1(record TEXT NOT NULL,sha TEXT PRIMARY KEY)",
        "CREATE TABLE seven_checkpoint_v1(id INTEGER PRIMARY KEY CHECK(id=1),ordinal INTEGER NOT NULL,sha TEXT NOT NULL,heads TEXT NOT NULL)",
        "CREATE TABLE seven_episodes_v1(ordinal INTEGER PRIMARY KEY,episode TEXT UNIQUE NOT NULL,record TEXT NOT NULL,sha TEXT NOT NULL)")
def raw(v):return json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False)
def schedule(data):
    require(set(data)=={'practice','held'} and len(data['practice'])==18 and len(data['held'])==34,'seven runtime exact bounded cohort')
    return [{'episode':f'dev241-{phase}-{i}','phase':phase,'payload_sha256':_hash(r['payload']),'seed':241200+i+(100 if phase=='held' else 0)} for phase in ('practice','held') for i,r in enumerate(data[phase])]
def plan(admission,data,*,source_sha256,authority_sha256,verifier_sha256):
    for p in (source_sha256,authority_sha256,verifier_sha256):_hex(p)
    require(type(admission) is SevenAdmission and admission.checkpoint()==admission.pin and _head_pin(admission.bases)==HEADS,'seven runtime cold official admission')
    source=Path(admission.live.db.execute('PRAGMA database_list').fetchone()[2]);require(digest(source)==source_sha256,'seven runtime exact admitted file')
    e=admission.event;reg=admission.view.event['registry']
    return {'contract':CONTRACT,'session':e['session'],'admission_sha256':admission.pin,'source_database_sha256':source_sha256,
            'experiment_population_sha256':CURRENT,'owners':e['spec']['cores'],'initial_heads_sha256':HEADS,
            'encoder_sha256':_hash(['numeric-leading-symbol-registry-v1',reg]),'cohort_sha256':_hash(data),'schedule':schedule(data),
            'authority_sha256':authority_sha256,'verifier_sha256':verifier_sha256,'budget':BUDGET,'weight_budget_bytes':1048576,
            'mutable_owner':OWNER,'population_episode_authorized':True,'learning_authorized':True,'admission_authorized':False}

def advance(heads,z,c,phase,selection,episode,previous):
    update=None;new=dict(heads)
    if phase=='practice' and OWNER in selection['members']:
        _,u=step(heads[OWNER,''],z,c['activation_credit'][OWNER],episode=episode,owner=OWNER,previous_sha256=previous)
        rec=dict(u['record']);rec['contract']=STEP;rec['previous_checkpoint_sha256']=rec.pop('previous_experiment_sha256')
        pin=_hash(rec);new[OWNER,'']=(tuple(rec['weights']),rec['revision'],pin,STEP);update={'record':rec,'sha256':pin}
    return new,update

class SevenRuntime:
    def __init__(self,path,admission,data,grant,*,expected_grant_sha256,expected_checkpoint_sha256,expected_for,create=False):
        self.path=Path(path).resolve();self.admission=admission;self.data=data;self.grant=grant;self.expected_for=expected_for
        self.source=Path(admission.live.db.execute('PRAGMA database_list').fetchone()[2]).resolve()
        require(self.source!=self.path and _hash(grant)==expected_grant_sha256 and plan(admission,data,source_sha256=grant['source_database_sha256'],authority_sha256=grant['authority_sha256'],verifier_sha256=grant['verifier_sha256'])==grant,'seven runtime explicit grant')
        self.pin=expected_grant_sha256;self.registry=admission.view.event['registry'];self.rows=data['practice']+data['held'];self.bases=dict(admission.bases)
        self.genesis=_hash([CONTRACT,self.pin,HEADS]);self.db=sqlite3.connect(self.path,timeout=2)
        try:
            if create:
                require(expected_checkpoint_sha256==self.genesis,'seven runtime genesis pin');self.db.execute('BEGIN IMMEDIATE')
                try:
                    require(not self.db.execute("SELECT 1 FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'").fetchone(),'seven runtime new journal only')
                    for sql in SCHEMA:self.db.execute(sql)
                    self.db.execute('INSERT INTO seven_grant_v1 VALUES(?,?)',(raw(grant),self.pin))
                    self.db.execute('INSERT INTO seven_checkpoint_v1 VALUES(1,0,?,?)',(self.genesis,HEADS));self.db.commit()
                except BaseException:self.db.rollback();raise
            self.count,self.checkpoint_sha256,self.heads=self.replay(expected_checkpoint_sha256)
        except BaseException:self.db.close();raise

    def close(self):self.db.close()
    def source_check(self):require(digest(self.source)==self.grant['source_database_sha256'],'seven runtime admitted source immutable')
    def _record(self,ordinal,heads,previous,attempts,planned,actual):
        s=self.grant['schedule'][ordinal];row=self.rows[ordinal];p=row['payload'];z=encode(self.registry,p)
        require(_hash(p)==s['payload_sha256'],'seven runtime scheduled input')
        chosen=select(heads,z,self.grant['owners'],seed=s['seed'],explore=False)
        group=tuple(chosen['members']);subsets=[g for n in range(len(group)+1) for g in combinations(group,n)]
        require([tuple(a['members']) for a in attempts]==subsets,'seven runtime exact intervention membership')
        ep_grant={**self.grant,'episode':s['episode'],'current_heads_sha256':_head_pin(heads),'previous_checkpoint_sha256':previous}
        totals=dict(ZERO)
        for i,a in enumerate(attempts):
            w=a['workspace'];spec=w['spec'];members=tuple(a['members']);u=a['usage']
            require(_hash(w)==a['workspace_sha256'] and _hash(spec)==w['scope'] and spec['session']==self.grant['session']
                    and spec['episode']==s['episode'] and spec['population_sha256']==CURRENT and spec['owners']==self.grant['owners']
                    and spec['eligible']==list(members) and spec['payload_sha256']==_hash(p)
                    and spec['attempt']==f'{i}-{_hash([_hash(ep_grant),s["episode"],members])}'
                    and set(w['grants'])==set(w['consumed']) and w['resident_bytes']==0,'seven runtime exact workspace scope')
            verify_decisions(a['consent'],w)
            require(set(a['contributions'])==set(members) and all(y in (-1.,0.,1.) for y in a['contributions'].values())
                    and a['candidate']==math.fsum(a['contributions'].values()) and set(u)==set(METRICS)
                    and all(type(v) is int and v>=0 for v in u.values()) and u['owner_steps']==len(members)
                    and u['subsets']==u['oracle_calls']==1 and u['events']==len(w['events']) and u['activation_bytes']==w['published_bytes'],'seven runtime exact usage')
            for k in METRICS:totals[k]+=u[k]
        require(totals==actual and set(planned)==set(METRICS) and all(type(planned[k]) is int and 0<=actual[k]<=planned[k]<=BUDGET[k] for k in METRICS),'seven runtime resource cap')
        truth=self.expected_for(p);require(truth==row['expected'],'seven runtime independent verifier label')
        c=causal(attempts,chosen['members'],oracle_for(truth));new,update=advance(heads,z,c,s['phase'],chosen,s['episode'],previous)
        released=c['candidate'] if c['full']['verified'] else None
        return {'contract':CONTRACT,'session':self.grant['session'],'population_sha256':CURRENT,'grant_sha256':self.pin,
                'ordinal':ordinal+1,'episode':s['episode'],'phase':s['phase'],'payload_sha256':s['payload_sha256'],'previous_checkpoint_sha256':previous,
                'initial_heads_sha256':_head_pin(heads),'final_heads_sha256':_head_pin(new),'selection':chosen,'attempts':attempts,
                'planned':planned,'actual':actual,'causal':c,'update':update,'released':released,'correct':released==([truth] if truth is not None else None)},new

    def replay(self,expected):
        self.source_check();require(_hash(self.grant)==self.pin and _hash(self.data)==self.grant['cohort_sha256']
                and self.rows==self.data['practice']+self.data['held']
                and self.db.execute('SELECT record,sha FROM seven_grant_v1').fetchall()==[(raw(self.grant),self.pin)],'seven runtime exact stored grant and cohort')
        # No unexpected schema objects or rows accepted in the dedicated journal.
        require({r[0] for r in self.db.execute("SELECT sql FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'")}==set(SCHEMA),'seven runtime exact journal schema')
        rows=self.db.execute('SELECT ordinal,episode,record,sha FROM seven_episodes_v1 ORDER BY ordinal LIMIT ?',(len(self.rows)+1,)).fetchall();require(len(rows)<=len(self.rows),'seven runtime bounded journal')
        previous=self.genesis;heads=dict(self.bases)
        for i,(n,ep,raw_record,pin) in enumerate(rows):
            r=json.loads(raw_record);require(n==i+1 and ep==self.grant['schedule'][i]['episode'] and _hash(r)==pin and raw(r)==raw_record,'seven runtime receipt ancestry')
            want,heads=self._record(i,heads,previous,json.loads(raw(r['attempts'])),r['planned'],r['actual']);require(want==r,'seven runtime replay exact evidence');previous=pin
        require(self.db.execute('SELECT id,ordinal,sha,heads FROM seven_checkpoint_v1').fetchall()==[(1,len(rows),previous,_head_pin(heads))] and previous==expected,'seven runtime exact checkpoint pin')
        return len(rows),previous,heads

    def run(self,peers,*,episode,payload,expected_checkpoint_sha256):
        require(not self.db.in_transaction and expected_checkpoint_sha256==self.checkpoint_sha256 and self.count<len(self.rows),'seven runtime explicit current checkpoint')
        s=self.grant['schedule'][self.count];require(episode==s['episode'] and _hash(payload)==s['payload_sha256'],'seven runtime exact next input')
        require({o:p.artifact_sha256 for o,p in peers.items()}==self.grant['owners'],'seven runtime exact material identities')
        self.source_check();self.db.execute('BEGIN IMMEDIATE')
        try:
            # Validate the entire committed prefix inside the write lock before native calls.
            require(self.replay(self.checkpoint_sha256)==(self.count,self.checkpoint_sha256,self.heads),
                    'seven runtime exact live prefix')
            require(self.db.execute('SELECT ordinal,sha,heads FROM seven_checkpoint_v1 WHERE id=1').fetchone()==(self.count,self.checkpoint_sha256,_head_pin(self.heads)),'seven runtime stale checkpoint')
            for p in peers.values():p.ready()
            z=encode(self.registry,payload);chosen=select(self.heads,z,peers,seed=s['seed'],explore=False)
            ep_grant={**self.grant,'episode':episode,'current_heads_sha256':_head_pin(self.heads),'previous_checkpoint_sha256':self.checkpoint_sha256}
            planned,actual,attempts=execute_selected(peers,self.heads,z,payload,episode=episode,grant=ep_grant,members=tuple(chosen['members']),scope=self.grant['session'])
            r,new=self._record(self.count,self.heads,self.checkpoint_sha256,attempts,planned,actual);pin=_hash(r)
            for p in peers.values():p.ready()
            self.db.execute('INSERT INTO seven_episodes_v1 VALUES(?,?,?,?)',(self.count+1,episode,raw(r),pin))
            cur=self.db.execute('UPDATE seven_checkpoint_v1 SET ordinal=?,sha=?,heads=? WHERE id=1 AND ordinal=? AND sha=?',(self.count+1,pin,_head_pin(new),self.count,self.checkpoint_sha256));require(cur.rowcount==1,'seven runtime atomic CAS')
            self.source_check();self.db.commit()
        except BaseException:self.db.rollback();raise
        self.count+=1;self.checkpoint_sha256=pin;self.heads=new;return r
