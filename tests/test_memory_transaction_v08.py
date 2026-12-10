import json
import os
import sqlite3
import subprocess
import sys
from pathlib import Path
import pytest
from vibeweights.abi import ContractError
from vibeweights.context import Action, Op
from vibeweights.environment import Signal, EventLedger
from vibeweights.knowledge import Access, KnowledgeLedger
from vibeweights.knowledge_learning import Domain
from test_knowledge_learning_v08 import fixture, facts, close


def setup_chain(tmp_path):
    c,p,k,a,l=fixture(tmp_path)
    d=Domain('learned',3,2); rid=facts(k,a,d,{0:1})[0]
    l.prepare('job','first',d,[rid],method='DIRECT')
    assert l.promote('job',{0:1}.get,oracle_id='oracle')
    c.stage_affine('second','second',[[0,7]],[0],source_topic='learned:answer',target_scope='global',target_topic='result',parents=('first',))
    assert p.admit('second',[((0,1),(7,))])
    attach(p)
    return c,p,k,a,l,d,rid


def attach(p):
    # Test-only memory-action adapter; the resident affine core still computes.
    e=p._resident['second']
    e.memory_action=lambda snapshot,view: Action(Op.REMEMBER) if not view.remember and any(s.topic=='result' for s in snapshot) else None
    e.forward_with_memory=lambda snapshot,view:e.forward(snapshot)


def run(p,k,d,run_id='run1',validator=None,extra=()):
    return p.run([Signal('global','learned:query',d.encode(0)),*extra],('global','result'),
        {('global','learned:answer'):lambda s,v:v==(0.,1.),('global','result'):validator or (lambda s,v:v==(7.,))},
        knowledge=k,remember_experts=('second',),memory_run_id=run_id)


def test_guarded_commit_provenance_restart_and_source_revision(tmp_path):
    c,p,k,a,l,d,rid=setup_chain(tmp_path)
    result=run(p,k,d)
    assert result['status']=='OK' and result['value']==[7.]
    saved=result['remembered']['id']
    assert k.current_verified(saved,a).parents==(rid,)
    assert {b['expert'] for b in result['memory_core_provenance']}=={'first','second'}
    assert l.memory_runs.receipt('run1')==json.loads(json.dumps(result))
    with pytest.raises(ContractError,match='already recorded'): run(p,k,d)
    close(c,p,k)
    c,p,k,a,l=fixture(tmp_path); attach(p)
    assert l.memory_runs.receipt('run1')['remembered']['id']==saved
    k.store(a,scope='global',key='learned:entity:0',topic='learned',values=(0,),source='revision',status='VERIFIED',expected=rid)
    with pytest.raises(ContractError): k.current_verified(saved,a)
    assert l.audit_sources()==('first','second')
    assert l.memory_runs.receipt('run1')['status']=='OK' # historical only
    close(c,p,k)


def test_atomic_rollback_on_receipt_failure(tmp_path,monkeypatch):
    c,p,k,a,l,d,rid=setup_chain(tmp_path)
    before=k.db.execute('SELECT count(*) FROM dep_source_events_v08').fetchone()
    save=l.memory_runs.save
    def fail(*args):
        save(*args)
        raise RuntimeError('interrupted after receipt insert')
    with monkeypatch.context() as mp:
        mp.setattr(l.memory_runs,'save',fail)
        with pytest.raises(RuntimeError):run(p,k,d)
    assert not k.db.in_transaction and k.search(a,topic='result',status=None)==()
    assert k.db.execute('SELECT count(*) FROM dep_source_events_v08').fetchone()==before
    with pytest.raises(ContractError):l.memory_runs.receipt('run1')
    assert run(p,k,d)['status']=='OK'
    close(c,p,k)


def test_scope_and_invalid_goal_never_saved(tmp_path):
    c,p,k,a,l,d,rid=setup_chain(tmp_path)
    with pytest.raises(ContractError,match='scope cannot be widened'):
        run(p,k,d,extra=(Signal('private:second','private-input',(9,)),))
    assert k.search(a,topic='result',status=None)==()
    with pytest.raises(ContractError): l.memory_runs.receipt('run1')
    r=run(p,k,d,validator=lambda s,v:False)
    assert r['status']!='OK' and 'remembered' not in r
    assert l.memory_runs.receipt('run1')['status']!='OK'
    close(c,p,k)


def test_nested_writes_and_competing_connection(tmp_path):
    c,p,k,a,l,d,rid=setup_chain(tmp_path)
    other=KnowledgeLedger(tmp_path/'knowledge.sqlite');other.db.execute('PRAGMA busy_timeout=10')
    seen=[]
    def validator(s,v):
        with pytest.raises(ContractError,match='nested public'):
            k.store(a,scope='global',key='bad',topic='bad',values=(0,),source='test')
        with pytest.raises(ContractError,match='nested public'):k.link(a,rid,'self',rid)
        with pytest.raises(sqlite3.OperationalError,match='locked'):
            other.store(a,scope='global',key='bad',topic='bad',values=(0,),source='test')
        assert k.db.in_transaction
        seen.append(True)
        return v==(7.,)
    assert run(p,k,d,validator=validator)['status']=='OK' and seen
    assert k.search(a,topic='bad',status=None)==()
    other.close();close(c,p,k)


def test_external_ledger_and_nested_guard_rejected(tmp_path):
    c,p,k,a,l,d,rid=setup_chain(tmp_path)
    ev=EventLedger(tmp_path/'events.sqlite')
    with pytest.raises(ContractError,match='atomic source receipt'):
        p.run([],('global','result'),{},knowledge=k,remember_experts=('second',),ledger=ev)
    with l._guard():
        with pytest.raises(ContractError,match='outer source transaction'):run(p,k,d)
        assert k.db.in_transaction
    ev.close();close(c,p,k)


@pytest.mark.parametrize('boundary',['before-commit','after-commit'])
def test_process_exit_at_commit_boundary(tmp_path,boundary):
    c,p,k,a,l,d,rid=setup_chain(tmp_path);close(c,p,k)
    code='''import os,sys
from pathlib import Path
from test_memory_transaction_v08 import fixture,attach,run,Domain
c,p,k,a,l=fixture(Path(sys.argv[1]));attach(p)
if sys.argv[2]=='before-commit':
    original=l.memory_runs.save
    def stop(*args):
        original(*args);os._exit(73)
    l.memory_runs.save=stop
run(p,k,Domain('learned',3,2))
os._exit(73)
'''
    root=Path(__file__).resolve().parents[1]
    env=dict(os.environ,PYTHONPATH=os.pathsep.join([str(root/'src'),str(root/'tests')]),OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
    cp=subprocess.run([sys.executable,'-c',code,str(tmp_path),boundary],env=env,timeout=35)
    assert cp.returncode==73
    c,p,k,a,l=fixture(tmp_path);attach(p)
    if boundary=='before-commit':
        assert k.search(a,topic='result')==()
        with pytest.raises(ContractError):l.memory_runs.receipt('run1')
        assert run(p,k,d)['status']=='OK'
    else:
        receipt=l.memory_runs.receipt('run1'); assert receipt['status']=='OK'
        assert k.current_verified(receipt['remembered']['id'],a).values==(7.,)
        with pytest.raises(ContractError):run(p,k,d)
    close(c,p,k)


def attach_reads(p,rid):
    e=p._resident['second']
    actions=[Action(Op.SEARCH,topic='search-only'),Action(Op.READ,record=rid),
             Action(Op.EVICT,record=rid),Action(Op.READ,record=rid)]
    def action(snapshot,view):
        if not any(s.topic=='learned:answer' for s in snapshot):return None
        if actions:return actions.pop(0)
        if not view.remember and any(s.topic=='result' for s in snapshot):return Action(Op.REMEMBER)
        return None
    e.memory_action=action


def test_runtime_reads_count_actual_access_not_search_or_repeated_load(tmp_path):
    c,p,k,a,l,d,rid=setup_chain(tmp_path)
    hit=k.store(a,scope='global',key='unread',topic='search-only',values=(8,),source='fixture',status='VERIFIED')
    attach_reads(p,rid)
    result=run(p,k,d)
    assert result['status']=='OK'
    reads=[t for t in result['memory_trace'] if t[1]==int(Op.READ)]
    assert len(reads)==2 and all(t[0]=='second' and t[2]==rid for t in reads)
    events=result['memory_read_experience']
    assert len(events)==1 and events[0]['revision']==rid and events[0]['expert']=='second'
    assert events[0]['material']=='sha256:'+c.manifest('second')['sha256']
    counts=k.experience.projection(a,rid)['event_counts']
    assert counts['retrieved']==1
    assert counts['used']==counts['causal']==counts['verified_success']==0
    assert k.experience.projection(a,hit.id)['event_counts']['retrieved']==0
    assert l.memory_runs.receipt('run1')['memory_read_experience']==events
    close(c,p,k)
    c,p,k,a,l=fixture(tmp_path)
    assert l.memory_runs.receipt('run1')['memory_read_experience']==events
    assert k.experience.projection(a,rid)['event_counts']['retrieved']==1
    close(c,p,k)


def test_runtime_read_experience_atomic_and_non_successful_run(tmp_path,monkeypatch):
    c,p,k,a,l,d,rid=setup_chain(tmp_path)
    k.store(a,scope='global',key='unread',topic='search-only',values=(8,),source='fixture',status='VERIFIED')
    original=l.memory_runs.save
    def fail(result,run_id):
        assert len(result['memory_read_experience'])==1
        original(result,run_id)
        raise RuntimeError('after read receipt')
    attach_reads(p,rid)
    with monkeypatch.context() as m:
        m.setattr(l.memory_runs,'save',fail)
        with pytest.raises(RuntimeError,match='after read receipt'):run(p,k,d)
    assert k.experience.projection(a,rid)['event_counts']['retrieved']==0
    assert k.search(a,topic='result',status=None)==()
    with pytest.raises(ContractError):l.memory_runs.receipt('run1')
    attach_reads(p,rid)
    result=run(p,k,d,validator=lambda s,v:False)
    assert result['status']!='OK' and 'remembered' not in result
    assert len(result['memory_read_experience'])==1
    counts=k.experience.projection(a,rid)['event_counts']
    assert counts['retrieved']==1 and counts['used']==counts['verified_success']==0
    close(c,p,k)


def read_only(p,k,d,run_id='read-only',**kw):
    return p.run([Signal('global','learned:query',d.encode(0))],('global','result'),
        {('global','learned:answer'):lambda s,v:v==(0.,1.),
         ('global','result'):lambda s,v:v==(7.,)},
        knowledge=k,memory_run_id=run_id,**kw)


def attach_one_read(p,rid):
    e=p._resident['second']
    actions=[Action(Op.READ,record=rid)]
    e.memory_action=lambda snapshot,view:actions.pop(0) if actions and any(s.topic=='learned:answer' for s in snapshot) else None


def test_read_only_guarded_receipt_and_legacy_unrecorded_route(tmp_path):
    c,p,k,a,l,d,rid=setup_chain(tmp_path)
    attach_one_read(p,rid)
    legacy=read_only(p,k,d,run_id=None)
    assert legacy['status']=='OK' and 'memory_read_experience' not in legacy and 'run_id' not in legacy
    assert k.experience.projection(a,rid)['event_counts']['retrieved']==0
    attach_one_read(p,rid)
    result=read_only(p,k,d)
    assert result['status']=='OK' and 'remembered' not in result
    assert result['run_id']=='read-only' and len(result['memory_read_experience'])==1
    assert result['memory_read_experience'][0]['revision']==rid
    assert k.search(a,topic='result',status=None)==()
    assert k.experience.projection(a,rid)['event_counts']['retrieved']==1
    assert l.memory_runs.receipt('read-only')==json.loads(json.dumps(result))
    with pytest.raises(ContractError,match='already recorded'):read_only(p,k,d)
    with EventLedgerFixture(tmp_path) as ev:
        with pytest.raises(ContractError,match='atomic source receipt'):read_only(p,k,d,'external',ledger=ev)
    with l._guard():
        with pytest.raises(ContractError,match='outer source transaction'):read_only(p,k,d,'nested')
    close(c,p,k)
    c,p,k,a,l=fixture(tmp_path)
    assert l.memory_runs.receipt('read-only')['memory_read_experience']==result['memory_read_experience']
    assert k.experience.projection(a,rid)['event_counts']['retrieved']==1
    close(c,p,k)


from contextlib import contextmanager
@contextmanager
def EventLedgerFixture(path):
    ev=EventLedger(path/'read-only-events.sqlite')
    try:yield ev
    finally:ev.close()


def test_read_only_access_denial_and_atomic_receipt_failure(tmp_path,monkeypatch):
    c,p,k,a,l,d,rid=setup_chain(tmp_path)
    private=k.store(a,scope='private:'+a.expert,key='private',topic='private-test',
                    values=(9,),source='fixture',status='VERIFIED')
    assert a.expert!='second'
    attach_one_read(p,private.id)
    denied=read_only(p,k,d,'denied')
    assert denied['status']=='INVALID' and denied['faults']
    assert denied['memory_read_experience']==[]
    assert k.experience.projection(a,private.id)['event_counts']['retrieved']==0
    original=l.memory_runs.save
    def fail(result,run_id):
        original(result,run_id)
        raise RuntimeError('read-only receipt failure')
    attach_one_read(p,rid)
    with monkeypatch.context() as m:
        m.setattr(l.memory_runs,'save',fail)
        with pytest.raises(RuntimeError,match='read-only receipt failure'):read_only(p,k,d)
    assert k.experience.projection(a,rid)['event_counts']['retrieved']==0
    with pytest.raises(ContractError):l.memory_runs.receipt('read-only')
    attach_one_read(p,rid)
    assert read_only(p,k,d)['status']=='OK'
    assert k.experience.projection(a,rid)['event_counts']['retrieved']==1
    close(c,p,k)


def test_runtime_exposure_separate_from_read_and_use(tmp_path):
    c,p,k,a,l,d,rid=setup_chain(tmp_path)
    unused=k.store(a,scope='global',key='evicted',topic='extra',values=(8,),source='fixture',status='VERIFIED')
    e=p._resident['second']
    actions=[Action(Op.READ,record=unused.id),Action(Op.EVICT,record=unused.id),
             Action(Op.READ,record=rid)]
    e.memory_action=lambda snapshot,view:actions.pop(0) if actions and any(s.topic=='learned:answer' for s in snapshot) else None
    result=read_only(p,k,d)
    assert result['status']=='OK' and 'remembered' not in result
    assert {x['revision'] for x in result['memory_read_experience']}=={rid,unused.id}
    events=result['memory_exposure_experience']
    assert len(events)==1 and events[0]['revision']==rid and events[0]['expert']=='second'
    assert any(v['step']==events[0]['first_step'] and rid in v['records'] for v in result['memory_forward_views'])
    assert all(unused.id not in v['records'] for v in result['memory_forward_views'])
    for revision,expected in ((rid,1),(unused.id,0)):
        counts=k.experience.projection(a,revision)['event_counts']
        assert counts['retrieved']==1 and counts['opportunity']==expected
        assert counts['used']==counts['causal']==counts['verified_success']==0
    assert l.memory_runs.receipt('read-only')==json.loads(json.dumps(result))
    close(c,p,k)


def test_failed_forward_exposure_is_only_opportunity(tmp_path,monkeypatch):
    c,p,k,a,l,d,rid=setup_chain(tmp_path)
    e=p._resident['second']
    attach_one_read(p,rid)
    def fail(snapshot,view):
        if view.records:raise RuntimeError('failed forward')
        return e.forward(snapshot)
    e.forward_with_memory=fail
    result=read_only(p,k,d)
    assert result['status']=='INVALID'
    assert len(result['memory_exposure_experience'])==1
    counts=k.experience.projection(a,rid)['event_counts']
    assert counts['retrieved']==counts['opportunity']==1
    assert counts['used']==counts['causal']==counts['verified_success']==0
    close(c,p,k)


def test_exposure_requires_successful_read_binding_and_rolls_back(tmp_path,monkeypatch):
    c,p,k,a,l,d,rid=setup_chain(tmp_path)
    attach_one_read(p,rid)
    original=l.memory_runs._record_exposures
    def corrupt(result,run_id,accesses):
        result['memory_forward_views']=[{'step':1,'round':0,'expert':'second','records':(999999,)}]
        original(result,run_id,accesses)
    with monkeypatch.context() as m:
        m.setattr(l.memory_runs,'_record_exposures',corrupt)
        with pytest.raises(ContractError,match='requires successful read'):read_only(p,k,d)
    assert k.experience.projection(a,rid)['event_counts']['retrieved']==0
    with pytest.raises(ContractError):l.memory_runs.receipt('read-only')
    close(c,p,k)
