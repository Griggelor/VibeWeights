import sqlite3
import pytest
from vibeweights.abi import ContractError
from vibeweights.knowledge import KnowledgeLedger, Access
from vibeweights.dialogue_learning import DialogueLearning, verbalize_recall
from vibeweights.bootstrap import BootstrapExpert, BootstrapSpec


def make(k, session='plan'):
    return DialogueLearning(k, Access('alice'), scope='private:alice', session=session)


def premise(d, slot, a, b, *, expected=None):
    t=d.turn('t-'+slot+'-'+str(a)+'-'+str(b),'user',f'Voraussetzung: {a} vor {b}.')
    return d.annotate(slot,a,b,turns=(t.id,),category='assumption',expected=expected)


def test_derive_cold_recall_and_correct(tmp_path,monkeypatch):
    path=tmp_path/'knowledge.sqlite'
    with KnowledgeLedger(path) as k:
        d=make(k); x=premise(d,'one',1,2); y=premise(d,'two',2,3)
        r=d.derive('derive-1',1,3)['record']; assert r is not None
        assert {x.id,y.id} <= set(d.object(r)[0].parents)
        assert d.derive('unsupported',3,1)['record'] is None
    with KnowledgeLedger(path) as k:
        d=make(k)
        with monkeypatch.context() as m:
            m.setattr(DialogueLearning,'_verify',staticmethod(lambda *_:pytest.fail('recall recomputed proof')))
            ans=d.recall(1,3); assert ans['record']==r and ans['status']=='VERIFIED_CONDITIONAL'
            assert '1 vor 3' in verbalize_recall(ans)
        premise(d,'two',3,2,expected=y.id)
        assert d.recall(1,3)['status']=='UNKNOWN'
        with pytest.raises(ContractError):k.current_verified(r,d.access)
        assert k.read(r,d.access).values==(1,3)
        assert d.derive('derive-2',1,3)['record'] is None
        premise(d,'three',3,1)
        new=d.derive('derive-3',3,2)['record']; assert new is not None
        assert d.recall(3,2)['record']==new


def test_new_contradiction_invalidates_old_even_for_generic_read():
    with KnowledgeLedger(':memory:') as k:
        d=make(k); premise(d,'one',1,2); premise(d,'two',2,3)
        r=d.derive('r',1,3)['record']; premise(d,'cycle',3,1)
        with pytest.raises(ContractError): k.current_verified(r,d.access)
        assert d.recall(1,3)['status']=='UNKNOWN'
        assert d.derive('conflict',1,3)['record'] is None


def test_hypothesis_preference_scope_and_revision():
    with KnowledgeLedger(':memory:') as k:
        d=make(k); t=d.turn('t','assistant','I guess 1 before 3')
        h=d.annotate('guess',1,3,turns=(t.id,)); assert h.status=='HYPOTHESIS'
        p=d.annotate('want',1,3,turns=(t.id,),category='preference');assert p.status=='OBSERVED'
        with pytest.raises(ContractError):d.annotate('truth',1,3,turns=(t.id,),category='assumption')
        assert d.derive('no-proof',1,3)['record'] is None
        assert make(k,'other').recall(1,3)['status']=='UNKNOWN'
        with pytest.raises(ContractError): DialogueLearning(k,Access('bob'),scope='private:alice',session='plan')
        with pytest.raises(ContractError): DialogueLearning(k,Access('alice'),scope='global',session='plan')
        with pytest.raises(ContractError):d.turn('t','assistant','edit without expected revision')
        n=d.turn('t','assistant','corrected',expected=t.id);assert n.previous==t.id
        with pytest.raises(ContractError):d.annotate('old-source',2,3,turns=(t.id,))


def test_atomic_metadata_rollback_and_tamper():
    with KnowledgeLedger(':memory:') as k:
        d=make(k); premise(d,'one',1,2); premise(d,'two',2,3)
        before=k.db.execute('SELECT COUNT(*) FROM knowledge_v1').fetchone()
        k.db.set_authorizer(lambda action,t,*args:sqlite3.SQLITE_DENY if action==sqlite3.SQLITE_INSERT and t=='dialogue_runs_v1' else sqlite3.SQLITE_OK)
        try:
            with pytest.raises(sqlite3.Error):d.derive('failed',1,3)
        finally:k.db.set_authorizer(None)
        assert k.db.execute('SELECT COUNT(*) FROM knowledge_v1').fetchone()==before
        assert d.recall(1,3)['status']=='UNKNOWN'
        r=d.derive('ok',1,3)['record']
        with pytest.raises(ContractError):d.derive('ok',1,3)
        with k.db:k.db.execute('UPDATE dialogue_objects_v1 SET sha=? WHERE id=?',('0'*64,r))
        assert d.recall(1,3)['status']=='UNKNOWN'


def test_local_teacher_only_hypothesis(monkeypatch):
    with KnowledgeLedger(':memory:') as k:
        d=make(k); t=d.turn('t','user','Ich denke 1 kommt vor 3')
        teacher=BootstrapExpert(BootstrapSpec('teacher','test-fixture')); calls=[]
        def fixture(self,text):
            calls.append(text); return {'expert':'teacher','model':'test-fixture','origin':'PRETRAINED','transport':'LOCAL_TEXT','verified':False,'proposal':'{"a":1,"b":3}'}
        monkeypatch.setattr(BootstrapExpert,'propose',fixture)
        with pytest.raises(ContractError):d.bootstrap_hypothesis('guess',teacher,turns=(t.id,))
        assert not calls
        h=d.bootstrap_hypothesis('guess',teacher,turns=(t.id,),allow_local_text=True)
        assert h.status=='HYPOTHESIS' and d.object(h.id)[1]['teacher']['model']=='test-fixture'
        assert len(calls)==1 and d.derive('r',1,3)['record'] is None


def test_actual_walk_witness_independent_check_and_rollback(monkeypatch):
    from vibeweights.dialogue_learning import _MemoryExpert
    with KnowledgeLedger(':memory:') as k:
        d=make(k); x=premise(d,'one',1,2); y=premise(d,'two',2,3)
        premise(d,'unused',4,5)
        with pytest.raises(ContractError,match='discontinuity'):
            d._verify_witness((1,3),[x,y],(y.id,x.id))
        with pytest.raises(ContractError,match='source'):
            d._verify_witness((1,3),[x,y],(x.id,9999))
        before=k.db.execute('SELECT COUNT(*) FROM knowledge_v1').fetchone()
        original=_MemoryExpert.forward_with_memory
        def corrupt(self,*args,**kwargs):
            result=original(self,*args,**kwargs)
            if result and not self.recall:self.witness=(y.id,x.id)
            return result
        with monkeypatch.context() as m:
            m.setattr(_MemoryExpert,'forward_with_memory',corrupt)
            with pytest.raises(ContractError,match='discontinuity'):
                d.derive('bad-witness',1,3)
        assert k.db.execute('SELECT COUNT(*) FROM knowledge_v1').fetchone()==before
        assert d.recall(1,3)['record'] is None
        r=d.derive('good-witness',1,3)
        assert r['witness']==[x.id,y.id] and d.object(r['record'])[1]['witness']==r['witness']
        assert d.recall(1,3)['record']==r['record']


def test_witness_requires_single_actual_invocation_view(monkeypatch):
    from vibeweights.dialogue_learning import DialogueLearning
    with KnowledgeLedger(':memory:') as k:
        d=make(k); x=premise(d,'one',1,2); y=premise(d,'two',2,3)
        original=DialogueLearning._environment
        def corrupt(self,*args,**kwargs):
            result=original(self,*args,**kwargs)
            if kwargs.get('with_witness'):
                env,witness=result
                env['memory_forward_views']=[{'step':1,'round':0,'expert':self.access.expert,'records':(x.id,)},
                                             {'step':2,'round':1,'expert':self.access.expert,'records':(y.id,)}]
                return env,witness
            return result
        before=k.db.execute('SELECT COUNT(*) FROM knowledge_v1').fetchone()
        with monkeypatch.context() as m:
            m.setattr(DialogueLearning,'_environment',corrupt)
            with pytest.raises(ContractError,match='actual invocation view'):
                d.derive('bad-view',1,3)
        assert k.db.execute('SELECT COUNT(*) FROM knowledge_v1').fetchone()==before
        assert d.recall(1,3)['record'] is None
        r=d.derive('good-view',1,3)
        assert r['witness']==[x.id,y.id]
        assert any(set(r['witness'])<=set(v['records']) for v in r['environment']['memory_forward_views'])


def test_formal_necessity_distinguishes_used_from_required_and_revokes(tmp_path):
    path=tmp_path/'necessity.sqlite'
    with KnowledgeLedger(path) as k:
        d=make(k)
        first=premise(d,'first',1,2)
        duplicate=premise(d,'duplicate',1,2)
        required=premise(d,'required',2,3)
        irrelevant=premise(d,'irrelevant',4,5)
        proof=d.derive('baseline',1,3)
        assert required.id in proof['witness'] and len(proof['witness'])==2
        before=k.db.execute('SELECT COUNT(*) FROM dialogue_runs_v1').fetchone()
        result=d.assess_necessity('ablate-1',proof['record'])
        assert result['necessary']==[required.id]
        assert len(result['trials'])==5
        assert result['trials'][0]['omitted'] is None and result['trials'][0]['entails']
        for trial in result['trials']:
            assert trial['entails']==(trial['omitted']!=required.id)
            assert not trial['environment']['faults']
            if trial['omitted'] is not None:
                assert all(trial['omitted'] not in v['records'] for v in trial['environment']['memory_forward_views'])
        assert k.db.execute('SELECT COUNT(*) FROM dialogue_runs_v1').fetchone()==before
        assert d.object(result['record'])[1]['trials']==result['trials']
        assert d.recall(1,3)['record']==proof['record']
        for rec in (first,duplicate,required,irrelevant):
            counts=k.experience.projection(d.access,rec.id)['event_counts']
            assert counts['causal']==int(rec==required)
            assert counts['verified_success']==counts['confirmation']==0
        with pytest.raises(ContractError,match='duplicate assessment'):
            d.assess_necessity('ablate-1',proof['record'])
        repeated=d.assess_necessity('ablate-2',proof['record'])
        assert repeated['necessary']==result['necessary']
        p=k.experience.projection(d.access,required.id)
        assert p['event_counts']['causal']==2
        assert p['declared_evidence_group_counts']['causal']==1
    with KnowledgeLedger(path) as k:
        d=make(k)
        assert d.object(result['record'])[1]['necessary']==[required.id]
        assert k.current_verified(result['record'],d.access).parents==(proof['record'],)
        premise(d,'irrelevant',5,4,expected=irrelevant.id)
        with pytest.raises(ContractError):k.current_verified(result['record'],d.access)
        p=k.experience.projection(d.access,required.id)
        assert p['event_counts']['causal']==2 and p['live_verified_evidence_group_counts']['causal']==0
        with pytest.raises(ContractError):d.assess_necessity('stale',proof['record'])


def test_formal_necessity_single_edge_and_atomic_inconclusive(tmp_path,monkeypatch):
    with KnowledgeLedger(tmp_path/'necessity.sqlite') as k:
        d=make(k); x=premise(d,'one',1,2)
        proof=d.derive('baseline',1,2)
        tables=('knowledge_v1','knowledge_heads_v1','dialogue_objects_v1','dialogue_runs_v1','knowledge_experience_v1')
        def counts():return [k.db.execute('SELECT COUNT(*) FROM '+t).fetchone() for t in tables]
        before=counts(); original=DialogueLearning._environment
        def corrupt(self,*args,**kw):
            result,witness=original(self,*args,**kw)
            if kw.get('omit') is not None:result['status']='BUDGET'
            return result,witness
        with monkeypatch.context() as m:
            m.setattr(DialogueLearning,'_environment',corrupt)
            with pytest.raises(ContractError,match='inconclusive execution'):
                d.assess_necessity('probe',proof['record'])
        assert counts()==before
        k.db.set_authorizer(lambda action,t,*args:sqlite3.SQLITE_DENY if action==sqlite3.SQLITE_INSERT and t=='knowledge_experience_v1' else sqlite3.SQLITE_OK)
        try:
            with pytest.raises(sqlite3.Error):d.assess_necessity('probe',proof['record'])
        finally:k.db.set_authorizer(None)
        assert counts()==before
        result=d.assess_necessity('probe',proof['record'])
        assert result['necessary']==[x.id]
        assert result['trials'][1]['environment']['status']=='STAGNATION'
        assert d.recall(1,2)['record']==proof['record']
