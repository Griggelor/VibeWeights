import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import review_scoped_causal_learning as m
from vibeweights.dialogue_learning import pin
from vibeweights.abi import ContractError

def fixture(world,forget=False):
    h=('a' if world=='a' else 'b')*64;rows=m.cohort(world)
    def reply(text):return dict(text=text,terminated=True,tokens=[1],prefix_sha256='1'*64,prefix_tokens=4)
    anchors=[dict(question=q,**reply('neutral')) for q in m.ANCHORS]
    arms={};cc={};annotations=[]
    for arm in ('parent','clone','explicit-reference',*m.ARMS):
        child=arm in m.ARMS
        state=(('2' if world=='a' else '3') if arm=='aligned' else ('4' if world=='a' else '5'))*64 if child else m.PARENT
        if child:
            cc[arm]=dict(status='CONSTRUCTED',basis=arm,parent_state_sha256=m.PARENT,admission=False,
                formal_qualification=False,steps=m.STEPS,relative_cap=m.CAP,probe=dict(passed=True,basis_sha256='6'*64),
                realized_relative_change=.01,source_unchanged=True,state_sha256=state,
                rounded_interference=dict(rounded_weight_sha256='7'*64),candidate_weight_sha256='7'*64)
            if arm=='protected':cc[arm]['protection_geometry']=dict(anchor_cache_sha256='8'*64,
                basis_sha256='6'*64,unrounded_relative_activation_leakage=0.)
        rr=[]
        for q in rows:
            good=arm=='protected' or (arm=='aligned' and q['kind']=='rule') or q['kind'] in ('scope','retention')
            if forget and arm=='protected' and q['kind']=='retention':good=False
            text=q['criterion'] if good else 'Fixture wrong answer.'
            x=dict(id=q['id'],**reply(text));rr.append(x)
            annotations.append(dict(arm=arm,id=q['id'],native_sha256=pin(x),verdict='correct' if good else 'incorrect',
                                    rationale='Synthetic fixture annotation, not actual semantic evidence.'))
        arms[arm]=dict(state_sha256=state,rows=rr,rehearsal=anchors)
    r=dict(contract=m.CONTRACT,status='COMPLETED',world=world,source=dict(state_sha256=m.PARENT),
           cohort=rows,cohort_sha256=pin(rows),source_unchanged=True,all_candidates_frozen_before_held=True,
           independent_full_model_reload=True,full_durable_child_archive=False,formal_qualification=False,
           dev485_waiver=False,admission=False,population_evaluated=False,training_authorized=False,
           semantic_disposition='UNREVIEWED',construction=cc,arms=arms,training_steps=2*m.STEPS,
           native_held_generations=5*len(rows),native_rehearsal_generations=5*len(anchors),anchors=anchors,
           anchor_cache_sha256='8'*64,source_bundle=h,compiled_sha256=h)
    v=dict(contract=m.REVIEW,world=world,reviewer='fixture',report_sha256=h,rows=annotations)
    return r,h,v

def test_paired_gate_never_authorizes_admission():
    a=fixture('a');b=fixture('b')
    v=m.compare(*a,*b)
    assert v['candidate_diagnostics']['protected']['eligible_for_followup']
    assert not v['candidate_diagnostics']['aligned']['eligible_for_followup']
    assert not v['admission'] and not v['training_authorized']
    b=fixture('b',True)
    assert not m.compare(*a,*b)['candidate_diagnostics']['protected']['eligible_for_followup']

def test_complete_review_hash_binding():
    a=fixture('a');b=fixture('b')
    a[2]['rows'].pop()
    with pytest.raises(ContractError):m.compare(*a,*b)
