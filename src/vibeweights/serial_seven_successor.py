"""Bounded reusable successor journal on an exact completed seven-owner prefix.

Each segment owns a separate database and grant, linked to the prior file,
checkpoint and heads. Old receipt schemas and dev241 pins are preserved.
Trusted local host; external pins are required, not user signatures.
"""
import sqlite3
from pathlib import Path
from .factory import digest
from .qwen3_fragments import _hash,_hex
from .serial_persistent_runtime import _head_pin
from .serial_seven_runtime import SevenRuntime,SCHEMA,raw,CONTRACT
from .social_serial import require

SUCCESSOR='serial-seven-successor-segment-v1'
MAX_SEGMENTS=8
MAX_CASES=64

def schedule(data,ordinal):
    require(type(ordinal) is int and 2<=ordinal<=MAX_SEGMENTS and set(data)=={'practice','held'}
            and all(type(data[k]) is list and len(data[k])>0 for k in data)
            and sum(map(len,data.values()))<=MAX_CASES,'seven successor bounded segment')
    rows=[{'episode':f'seven-segment-{ordinal}-{phase}-{i}','phase':phase,'payload_sha256':_hash(r['payload']),
           'seed':242000+1000*ordinal+100*(phase=='held')+i} for phase in ('practice','held') for i,r in enumerate(data[phase])]
    require(len({r['payload_sha256'] for r in rows})==len(rows),'seven successor unique payloads')
    return rows

def lineage(parent):
    out=[];p=parent
    while type(p) is SevenSuccessor:
        require(len(out)<MAX_SEGMENTS,'seven successor lineage bound');out.append(p);p=p.parent
    require(type(p) is SevenRuntime,'seven successor exact root runtime')
    out.append(p)
    require(len({p.path for p in out})==len(out),'seven successor independent lineage stores')
    return list(reversed(out))

def plan(parent,data,*,previous_checkpoint_sha256,previous_file_sha256,authority_sha256,verifier_sha256):
    for p in (previous_checkpoint_sha256,previous_file_sha256,authority_sha256,verifier_sha256):_hex(p)
    chain=lineage(parent);ordinal=len(chain)+1
    require(parent.admission.checkpoint()==parent.admission.pin and parent.count==len(parent.rows)
            and not parent.db.in_transaction and digest(parent.path)==previous_file_sha256
            and parent.replay(previous_checkpoint_sha256)==(parent.count,parent.checkpoint_sha256,parent.heads),
            'seven successor exact completed cold predecessor')
    scheduled=schedule(data,ordinal)
    used={r['payload_sha256'] for p in chain for r in p.grant['schedule']}
    require(not used.intersection(r['payload_sha256'] for r in scheduled),'seven successor no prior payload reuse')
    return {**parent.grant,'contract':CONTRACT,'segment_contract':SUCCESSOR,'segment':ordinal,
            'previous_grant_sha256':parent.pin,'previous_checkpoint_sha256':previous_checkpoint_sha256,
            'previous_file_sha256':previous_file_sha256,'initial_heads_sha256':_head_pin(parent.heads),
            'cohort_sha256':_hash(data),'schedule':scheduled,'authority_sha256':authority_sha256,
            'verifier_sha256':verifier_sha256}

class SevenSuccessor(SevenRuntime):
    def __init__(self,path,parent,data,grant,*,expected_grant_sha256,expected_checkpoint_sha256,expected_for,create=False):
        self.parent=parent;self.path=Path(path).resolve();self.admission=parent.admission
        self.source=parent.source;self.data=data;self.rows=data['practice']+data['held'];self.grant=grant
        self.expected_for=expected_for;self.pin=expected_grant_sha256;self.registry=parent.registry;self.bases=dict(parent.heads)
        chain=lineage(parent);self.ancestor_pins=tuple((p.path,digest(p.path)) for p in chain)
        require(self.path not in {self.source,*[p.path for p in chain]} and _hash(grant)==self.pin
                and plan(parent,data,previous_checkpoint_sha256=grant['previous_checkpoint_sha256'],
                         previous_file_sha256=grant['previous_file_sha256'],authority_sha256=grant['authority_sha256'],
                         verifier_sha256=grant['verifier_sha256'])==grant,'seven successor explicit grant and separate store')
        self.genesis=_hash([SUCCESSOR,self.pin,grant['previous_checkpoint_sha256'],grant['initial_heads_sha256']])
        require(create or self.path.is_file(),'seven successor existing journal required')
        self.db=sqlite3.connect(self.path,timeout=2)
        try:
            if create:
                require(expected_checkpoint_sha256==self.genesis,'seven successor explicit genesis pin')
                self.db.execute('BEGIN IMMEDIATE')
                try:
                    require(not self.db.execute("SELECT 1 FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'").fetchone(),'seven successor new journal only')
                    for sql in SCHEMA:self.db.execute(sql)
                    self.db.execute('INSERT INTO seven_grant_v1 VALUES(?,?)',(raw(grant),self.pin))
                    self.db.execute('INSERT INTO seven_checkpoint_v1 VALUES(1,0,?,?)',(self.genesis,grant['initial_heads_sha256']))
                    self.source_check();self.db.commit()
                except BaseException:self.db.rollback();raise
            self.count,self.checkpoint_sha256,self.heads=self.replay(expected_checkpoint_sha256)
        except BaseException:self.db.close();raise

    def source_check(self):
        super().source_check()
        require(self.ancestor_pins[-1][1]==self.grant['previous_file_sha256']
                and all(digest(path)==pin for path,pin in self.ancestor_pins),'seven successor immutable ancestor journals')
