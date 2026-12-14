import pytest
import torch
from vibeweights.abi import ContractError
from vibeweights.knowledge import KnowledgeLedger,Access
from vibeweights.latent_local_depth import pin
from vibeweights.latent_intergroup import run
from vibeweights.semantic_ready_output import release
from test_latent_group_recurrence_v08 import make
from test_latent_intergroup_v08 import group

def test_ready_requires_current_evidence_and_separate_fidelity(tmp_path):
    g=group('ga',make('a'))
    _,trace=run([g],session='s',episode='e',offers=[],requests=[],waves=1,
        max_private_steps=1,max_group_rounds=1,max_total_steps=1)
    ledger=KnowledgeLedger(tmp_path/'k.sqlite')
    access=Access('a',('group:ga',))
    try:
        fact=ledger.store(access,scope='global',key='fact',topic='count',values=(2,),source='observation',status='VERIFIED')
        c=dict(session='s',scope='group:ga',unit='u',revision=1,previous=None,group='ga',
            state_sha256=trace['final_state_sha256']['ga'],claim='There are two items.',
            records=[fact.id],correction=False,status='READY')
        def verify(u,rows):
            return rows[0]['values']==[2] and u['candidate']['claim']=='There are two items.'
        def render(u):return u['candidate']['claim']
        def fidelity(u,s):return s==u['candidate']['claim']
        kw=dict(trace=trace,expected_trace_sha256=pin(trace),content_verifier=verify,
            content_verifier_sha256='1'*64,renderer=render,renderer_sha256='2'*64,
            fidelity_verifier=fidelity,fidelity_verifier_sha256='3'*64,permit_output=True)
        with pytest.raises(ContractError,match='explicit semantic READY'):
            release(ledger,access,candidate={**c,'status':'HALT'},**kw)
        with pytest.raises(ContractError,match='actual recursion state'):
            release(ledger,access,candidate={**c,'state_sha256':'0'*64},**kw)
        with pytest.raises(ContractError,match='fidelity refused'):
            release(ledger,access,candidate=c,**{**kw,'renderer':lambda u:'There are three items.'})
        assert ledger.db.execute('SELECT count(*) FROM semantic_ready_output_v1').fetchone()==(0,)
        first=release(ledger,access,candidate=c,**kw)
        assert first['receipt']['output']=='There are two items.'
        assert not first['receipt']['production_release_authorized']
        with pytest.raises(ContractError,match='stale semantic output revision'):
            release(ledger,access,candidate=c,**kw)
        new=ledger.store(access,scope='global',key='fact',topic='count',values=(3,),source='new-observation',
            status='VERIFIED',expected=fact.id)
        update={**c,'revision':2,'previous':first['sha256'],'correction':True,'claim':'There are three items.'}
        with pytest.raises(ContractError,match='current verified knowledge required'):
            release(ledger,access,candidate=update,**kw)
        second=release(ledger,access,candidate={**update,'records':[new.id]},**{**kw,
            'content_verifier':lambda u,rows:rows[0]['values']==[3] and u['candidate']['claim']=='There are three items.'})
        assert second['receipt']['correction'] and second['receipt']['candidate']['previous']==first['sha256']
        assert ledger.db.execute('SELECT count(*) FROM semantic_ready_output_v1').fetchone()==(2,)
    finally:ledger.close()

def test_stale_during_rendering_and_scope_widening_are_refused(tmp_path):
    g=group('ga',make('a'))
    _,trace=run([g],session='s',episode='e',offers=[],requests=[],waves=1,max_private_steps=1,max_group_rounds=1,max_total_steps=1)
    ledger=KnowledgeLedger(tmp_path/'k.sqlite');access=Access('a',('group:ga',))
    try:
        fact=ledger.store(access,scope='group:ga',key='fact',topic='count',values=(2,),source='observation',status='VERIFIED')
        c=dict(session='s',scope='group:ga',unit='u',revision=1,previous=None,group='ga',
            state_sha256=trace['final_state_sha256']['ga'],claim='Two items.',records=[fact.id],correction=False,status='READY')
        def renderer(u):
            ledger.store(access,scope='group:ga',key='fact',topic='count',values=(3,),source='correction',
                status='VERIFIED',expected=fact.id)
            return u['candidate']['claim']
        kw=dict(trace=trace,expected_trace_sha256=pin(trace),content_verifier=lambda u,e:True,
            content_verifier_sha256='1'*64,renderer=renderer,renderer_sha256='2'*64,
            fidelity_verifier=lambda u,s:True,fidelity_verifier_sha256='3'*64,permit_output=True)
        with pytest.raises(ContractError,match='cannot widen evidence scope'):
            release(ledger,access,candidate={**c,'scope':'global'},**kw)
        with pytest.raises(ContractError,match='current verified knowledge required'):
            release(ledger,access,candidate=c,**kw)
        assert ledger.db.execute('SELECT count(*) FROM semantic_ready_output_v1').fetchone()==(0,)
    finally:ledger.close()
