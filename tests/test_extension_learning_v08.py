import pytest
from vibeweights.abi import ContractError
from vibeweights.knowledge_learning import Domain
from vibeweights.task_learning import TaskLearning
from vibeweights.extension_learning import ExtensionLearning
from test_knowledge_learning_v08 import fixture, close, facts
from test_learning_initiative_v08 import Model


def setup(tmp_path):
    c,p,k,a,l=fixture(tmp_path);d=Domain('catalog',4,3)
    l.prepare('base-job','base',d,facts(k,a,d,{0:1}),method='DIRECT')
    assert l.promote('base-job',{0:1}.get,oracle_id='oracle')
    t=TaskLearning(l);assert t.observe('gap',d,2)['outcome']=='ABSTAINED'
    return c,p,k,a,l,d,t,ExtensionLearning(t)


def stage(e,m,**kw):
    args=dict(request='learn entity 2',job_id='new-job',expert_id='new',oracle={0:1,2:2}.get,oracle_id='oracle')
    args.update(kw);return e.stage('gap',m,**args)

@pytest.mark.parametrize('method',['DIRECT','TRAINED'])
def test_extension_additive_restart(tmp_path,method):
    c,p,k,a,l,d,t,e=setup(tmp_path);sha=c.manifest('base')['sha256'];m=Model('{"entity":2,"label":2}')
    assert stage(e,m,method=method)['state']=='STAGED' and p.resident_ids()==('base',)
    assert e.promote('new-job',{0:1,2:2}.get,oracle_id='oracle')
    assert t.observe('after',d,2)['answer']==2 and t.observe('old',d,0)['answer']==1
    assert d.decode(p.compute('new',d.encode(0))) is None and c.manifest('base')['sha256']==sha
    close(c,p,k);c,p,k,a,l=fixture(tmp_path);t=TaskLearning(l);e=ExtensionLearning(t)
    assert stage(e,m,method=method)['state']=='ACTIVE' and len(m.prompts)==1
    assert t.observe('restart',d,2)['answer']==2 and len(l.intakes())==1 and len(c.list())==2
    close(c,p,k)

@pytest.mark.parametrize('raw',['{"entity":2,"label":1}','{"entity":1,"label":2}','{"entity":2,"label":2,"label":1}','{"entity":true,"label":2}'])
def test_bad_teacher_no_writes(tmp_path,raw):
    c,p,k,a,l,d,t,e=setup(tmp_path)
    with pytest.raises(ContractError): stage(e,Model(raw))
    assert not l.intakes() and len(c.list())==1 and len(k.search(a,topic=d.topic))==1
    close(c,p,k)


def test_existing_fact_blocks_before_teacher(tmp_path):
    c,p,k,a,l,d,t,e=setup(tmp_path);facts(k,a,d,{2:2});m=Model('{}')
    with pytest.raises(ContractError): stage(e,m)
    assert not m.prompts and not l.intakes();close(c,p,k)


def test_recheck_after_model_io(tmp_path):
    c,p,k,a,l,d,t,e=setup(tmp_path)
    class Racing(Model):
        def propose(self,text):
            facts(k,a,d,{2:2});return super().propose(text)
    with pytest.raises(ContractError): stage(e,Racing('{"entity":2,"label":2}'))
    assert not l.intakes() and len(c.list())==1;close(c,p,k)


def test_pending_resume_after_failure(tmp_path,monkeypatch):
    c,p,k,a,l,d,t,e=setup(tmp_path);m=Model('{"entity":2,"label":2}')
    with monkeypatch.context() as mp:
        def crash(*a): raise RuntimeError('interrupted')
        mp.setattr(l,'resume_intake',crash)
        with pytest.raises(RuntimeError): stage(e,m)
    assert len(l.intakes())==1 and l.intakes()[0]['state']=='PENDING'
    close(c,p,k);c,p,k,a,l=fixture(tmp_path);e=ExtensionLearning(TaskLearning(l))
    assert stage(e,m)['state']=='STAGED' and len(m.prompts)==1
    with pytest.raises(ContractError): stage(e,m,request='changed')
    assert not e.promote('new-job',{2:1}.get,oracle_id='oracle')
    assert p.resident_ids()==('base',);close(c,p,k)


def test_conflict_review_preserves_safety_hold(tmp_path,monkeypatch):
    c,p,k,a,l,d,t,e=setup(tmp_path);stage(e,Model('{"entity":2,"label":2}'));assert e.promote('new-job',{2:2}.get,oracle_id='oracle')
    original=p.compute
    def faulty(id,x):
        if id=='base' and x==d.encode(2): return d.target(1)
        return original(id,x)
    monkeypatch.setattr(p,'compute',faulty)
    assert t.observe('conflict',d,2)['outcome']=='CONFLICT'
    r=e.review_conflict('review','conflict',{2:2}.get,oracle_id='oracle')
    assert r['disagreeing']==['base'] and r['outcome']=='EVIDENCE_RECORDED'
    assert e.review_conflict('review','conflict',{2:2}.get,oracle_id='oracle')==r
    assert p.resident_ids()==()
    assert {m['state'] for m in c.list()}=={'QUARANTINED'}
    assert e.review_conflict('unknown','conflict',{}.get,oracle_id='oracle')['outcome']=='UNRESOLVED'
    with pytest.raises(ContractError): e.review_conflict('review','conflict',{2:1}.get,oracle_id='oracle')
    close(c,p,k)


def test_guarded_extension_evidence_and_intake_are_atomic(tmp_path,monkeypatch):
    c,p,k,a,l,d,t,e=setup(tmp_path)
    m=Model('{"entity":2,"label":2}')
    def counts():
        return tuple(k.db.execute('SELECT COUNT(*) FROM '+table).fetchone()[0] for table in
                     ('knowledge_v1','knowledge_proposal_v1','knowledge_review_v1',
                      'knowledge_experience_v1','learning_intakes_v08'))
    before=counts()
    with monkeypatch.context() as mp:
        def fail(**kw): raise RuntimeError('injected intake failure')
        mp.setattr(l,'record_intake',fail)
        with pytest.raises(RuntimeError,match='injected'):
            stage(e,m)
    assert counts()==before and not k.db.in_transaction
    assert stage(e,m)['state']=='STAGED'
    assert counts()==tuple(x+y for x,y in zip(before,(3,1,1,1,1)))
    intake=l.intakes()[0]['spec']
    refs=intake['derivation']['guarded']
    claim=k.read(refs['claim'],a)
    proof=k.current_verified(refs['evidence'],a)
    target=k.current_verified(intake['roots'][0],a)
    assert claim.status=='HYPOTHESIS' and target.values==(2,)
    assert proof.values==(2,2) and target.parents==(proof.id,)
    assert k.experience.projection(a,target.id)['event_counts']['confirmation']==1
    assert k.experience.projection(a,target.id)['event_counts']['verified_success']==0
    assert stage(e,m)['state']=='STAGED' and len(m.prompts)==2
    assert counts()==tuple(x+y for x,y in zip(before,(3,1,1,1,1)))
    close(c,p,k)
    c,p,k,a,l=fixture(tmp_path);e=ExtensionLearning(TaskLearning(l))
    assert stage(e,m)['state']=='STAGED' and len(m.prompts)==2
    k.store(a,scope=proof.scope,key=proof.key,topic=proof.topic,values=proof.values,
            source='review',kind=proof.kind,status='INVALIDATED',expected=proof.id)
    with pytest.raises(ContractError):
        k.current_verified(target.id,a)
    with pytest.raises(ContractError):
        e.promote('new-job',{2:2}.get,oracle_id='oracle')
    close(c,p,k)
