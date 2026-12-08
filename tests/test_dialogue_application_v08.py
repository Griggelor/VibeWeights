import json,sqlite3,threading,urllib.request
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import pytest
from vibeweights.application import Application
from vibeweights.bootstrap import BootstrapExpert,BootstrapSpec
from vibeweights.dialogue_learning import DialogueLearning
from vibeweights.abi import ContractError
from vibeweights.local_api import make_server
ROOT=Path(__file__).resolve().parents[1]

@contextmanager
def teacher_fixture(responses):
    """Real loopback HTTP, scripted outputs, NOT language model inference."""
    calls=[]
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            raw=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
            calls.append({'path':self.path,'body':raw})
            message=json.loads(raw['messages'][0]['content'])
            text=message['excerpts'][0]['text']
            answer=responses[text]
            body=json.dumps({'choices':[{'message':{'content':answer}}]}).encode()
            self.send_response(200);self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
        def log_message(self,*args):pass
    with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
        t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
        try:yield BootstrapExpert(BootstrapSpec('fixture','scripted-test-not-llm',port=server.server_port,timeout=3)),calls
        finally:server.shutdown();t.join()

def make(path,teacher=None,allow=False,owner='alice'):
    return Application(ROOT,journal_path=path,dialogue_owner=owner,dialogue_teacher=teacher,allow_dialogue_text=allow)

def adopt(app,slot,h,expected=None):
    return app.dialogue('Ich übernehme genau diese vorgeschlagene Beziehung als Annahme.',action='adopt',slot=slot,proposal_id=h['record'],expected=expected)

def test_real_http_dialogue_atomic_recall_and_correction(tmp_path,monkeypatch):
    db=tmp_path/'journal.sqlite'
    data={'Zwei folgt auf eins.':'{"a":1,"b":2}','Drei erst nach zwei.':'{"a":2,"b":3}','Stimmt es, dass eins früher als drei kommt?':'{"a":1,"b":3}','Korrektur: Drei geht zwei voraus.':'{"a":3,"b":2}','Keine Reihenfolge angegeben.':'null','malformed':'{"a":true,"b":2}'}
    with teacher_fixture(data) as (teacher,calls):
        with make(db,teacher,True) as app:
            h=app.dialogue('Zwei folgt auf eins.',slot='p1'); assert h['status']=='HYPOTHESIS' and not h['verified']
            assert app.dialogue('Nicht herleitbar?',action='derive',query=[1,2])['record'] is None
            a=adopt(app,'a1',h); assert a['status']=='ASSUMPTION' and not a['verified']
            h2=app.dialogue('Drei erst nach zwei.',slot='p2'); b=adopt(app,'a2',h2)
            result=app.dialogue('Stimmt es, dass eins früher als drei kommt?',action='derive')
            assert result['conditional_verified'] and not result['verified'] and result['interpretation_verified'] is False
            proof=result['record']; assert app.learning.answer('default',result['answer_id'])[1]==result
            assert app.journal.history('default')[-1]['response']==result
            assert app.dialogue('Keine Reihenfolge angegeben.',slot='none')['record'] is None
            count=app.journal.db.execute('SELECT COUNT(*) FROM turns').fetchone()
            with pytest.raises(ContractError):app.dialogue('malformed',slot='bad')
            assert app.journal.db.execute('SELECT COUNT(*) FROM turns').fetchone()==count
            assert app.ask('Ist 3 mindestens 4?')['verified']
            assert len(calls)==5
            for c in calls:
                assert c['path']=='/v1/chat/completions' and c['body']['model']=='scripted-test-not-llm'
                e=json.loads(c['body']['messages'][0]['content'])['excerpts'];assert len(e)==1 and set(e[0])=={'actor','text'}
        with make(db,teacher,True) as app:
            with monkeypatch.context() as m:
                m.setattr(DialogueLearning,'_verify',staticmethod(lambda *_:pytest.fail('recall recomputed proof')))
                assert app.dialogue('Erinnerung',action='recall',query=[1,3])['record']==proof
            assert app.dialogue('Andere Sitzung',action='recall',query=[1,3],session='other')['record'] is None
            h3=app.dialogue('Korrektur: Drei geht zwei voraus.',slot='p3');adopt(app,'a2',h3,expected=b['record'])
            assert app.dialogue('Erinnerung',action='recall',query=[1,3])['record'] is None
            assert len(calls)==6
    with make(db) as app:
        assert app.dialogue('Ohne Modell',action='recall',query=[1,3])['status']=='UNKNOWN'
        with pytest.raises(ContractError):app.dialogue('Kein Versand',slot='disabled')
    with pytest.raises(ContractError,match='owner mismatch'):make(db,owner='bob')


def test_journal_failure_rolls_back_ledger_and_answer(tmp_path):
    with teacher_fixture({'eins vor zwei':'{"a":1,"b":2}'}) as (teacher,calls), make(tmp_path/'journal.sqlite',teacher,True) as app:
        h=app.dialogue('eins vor zwei',slot='p'); db=app.journal.db
        tables=('knowledge_v1','dialogue_objects_v1','knowledge_heads_v1','dialogue_runs_v1','answer_v05','turns')
        before=[db.execute('SELECT * FROM '+x).fetchall() for x in tables]
        db.set_authorizer(lambda action,t,*args:sqlite3.SQLITE_DENY if action==sqlite3.SQLITE_INSERT and t=='turns' else sqlite3.SQLITE_OK)
        try:
            with pytest.raises(sqlite3.Error):adopt(app,'a',h)
        finally:db.set_authorizer(None)
        assert [db.execute('SELECT * FROM '+x).fetchall() for x in tables]==before
        assert not db.in_transaction
        assert adopt(app,'a',h)['status']=='ASSUMPTION'


def test_loopback_api_and_no_request_control_of_teacher(tmp_path):
    with make(tmp_path/'journal.sqlite') as app,make_server(app,0) as server:
        def request(data):
            req=urllib.request.Request(f'http://127.0.0.1:{server.server_port}/v1/dialogue',data=json.dumps(data).encode(),headers={'Content-Type':'application/json'})
            out=[]
            def call():
                try:
                    with urllib.request.urlopen(req,timeout=3) as r:out.append((r.status,json.loads(r.read())))
                except urllib.error.HTTPError as e:out.append((e.code,json.loads(e.read())))
            thread=threading.Thread(target=call);thread.start();server.handle_request();thread.join();return out[0]
        status,body=request({'text':'Ist eins vor zwei?','action':'recall','query':[1,2]});assert status==200 and body['status']=='UNKNOWN'
        assert request({'text':'x','action':'propose','slot':'p','allow_local_text':True})[0]==400
        assert request({'text':'x','action':'propose','slot':'p'})[0]==400


def test_actual_dialogue_memory_experience_atomic_and_cold(tmp_path):
    path=tmp_path/'experience.sqlite'
    with teacher_fixture({'one before two':'{"a":1,"b":2}','two before three':'{"a":2,"b":3}'}) as (teacher,calls):
        with make(path,teacher,True) as app:
            first=adopt(app,'a1',app.dialogue('one before two',slot='p1'))
            second=adopt(app,'a2',app.dialogue('two before three',slot='p2'))
            proof=app.dialogue('typed derivation',action='derive',query=[1,3])
            assert proof['verified']
            ledger=app.dialogue_mode.ledger; access=app.dialogue_mode.access
            for assumption in (first,second):
                counts=ledger.experience.projection(access,assumption['record'])['event_counts']
                assert counts['retrieved']==counts['used']==1 and counts['causal']==0
            assert ledger.experience.projection(access,proof['record'])['event_counts']['retrieved']==0
        with make(path) as app:
            ledger=app.dialogue_mode.ledger; access=app.dialogue_mode.access
            assert app.dialogue('cold typed recall',action='recall',query=[1,3])['record']==proof['record']
            counts=ledger.experience.projection(access,proof['record'])['event_counts']
            assert counts['retrieved']==counts['used']==1
            assert counts['causal']==counts['verified_success']==0
            assert app.dialogue('unknown',action='recall',query=[3,1])['record'] is None
            before=ledger.db.execute('SELECT * FROM knowledge_experience_v1 ORDER BY event_id').fetchall()
            ledger.db.set_authorizer(lambda action,t,*args:sqlite3.SQLITE_DENY if action==sqlite3.SQLITE_INSERT and t=='turns' else sqlite3.SQLITE_OK)
            try:
                with pytest.raises(sqlite3.Error):
                    app.dialogue('rollback',action='recall',query=[1,3])
            finally:
                ledger.db.set_authorizer(None)
            assert ledger.db.execute('SELECT * FROM knowledge_experience_v1 ORDER BY event_id').fetchall()==before
            assert not ledger.db.in_transaction
        with make(path) as app:
            counts=app.dialogue_mode.ledger.experience.projection(app.dialogue_mode.access,proof['record'])['event_counts']
            assert counts['retrieved']==counts['used']==1


def test_literal_profile_existing_application_and_cold_recall(tmp_path):
    from dataclasses import replace
    from vibeweights.dialogue_grounding import PROFILE
    path=tmp_path/'alias.sqlite'
    responses={'Task 1 follows task 2.':'{"a":2,"b":1}',
               'Task 1 comes before task 2.':'{"a":1,"b":2}',
               'Is task 1 before task 2?':'{"a":1,"b":2}',
               'Correction: task 1, not task 2, follows task 3.':'{"a":3,"b":1}',
               'Invalid task 1 and task 2.':'{"a":3,"b":1}'}
    with teacher_fixture(responses) as (teacher,calls):
        teacher=BootstrapExpert(replace(teacher.spec,dialogue_profile=PROFILE))
        with make(path,teacher,True) as app:
            first=app.dialogue('Task 42 follows task 17.',slot='p1')
            assert first['query']==[17,42] and first['status']=='HYPOTHESIS' and not first['verified']
            adopt(app,'a1',first)
            second=adopt(app,'a2',app.dialogue('Task 42 comes before task 59.',slot='p2'))
            proof=app.dialogue('Is task 17 before task 59?',action='derive')
            assert proof['conditional_verified'] and not proof['interpretation_verified']
            count=app.journal.db.execute('SELECT COUNT(*) FROM turns').fetchone()
            with pytest.raises(ContractError):
                app.dialogue('Invalid task 17 and task 59.',slot='bad')
            assert app.journal.db.execute('SELECT COUNT(*) FROM turns').fetchone()==count
            corrected=app.dialogue('Correction: task 63, not task 59, follows task 42.',slot='p3')
            assert corrected['query']==[42,63]
            adopt(app,'a2',corrected,expected=second['record'])
            new=app.dialogue('Is task 17 before task 63?',action='derive')
            assert new['conditional_verified']
        assert len(calls)==6
    with make(path) as app:
        assert app.dialogue('typed old recall',action='recall',query=[17,59])['record'] is None
        assert app.dialogue('typed corrected recall',action='recall',query=[17,63])['record']==new['record']


def test_direct_literal_guard_persisted_original_turn_binding(tmp_path):
    from dataclasses import replace
    from vibeweights.dialogue_grounding import DIRECT_PROFILE
    path=tmp_path/'direct-guard.sqlite'
    responses={'Task 42 follows task 17.':'{"a":17,"b":42}',
               'Task 42 comes before task 59.':'{"a":42,"b":59}',
               'Invalid task 17 and task 59.':'{"a":3,"b":17}'}
    with teacher_fixture(responses) as (teacher,calls):
        teacher=BootstrapExpert(replace(teacher.spec,dialogue_profile=DIRECT_PROFILE))
        with make(path,teacher,True) as app:
            h=app.dialogue('Task 42 follows task 17.',slot='p1')
            assert h['adapter']['literal_guard']=={'profile':DIRECT_PROFILE,'ids':[42,17]}
            d=DialogueLearning(app.dialogue_mode.ledger,app.dialogue_mode.access,scope='private:alice',session='default')
            _,meta=d.object(h['record'])
            assert meta['teacher']==h['adapter']
            forged={**h['adapter'],'literal_guard':{'profile':DIRECT_PROFILE,'ids':[42,3]}}
            with pytest.raises(ContractError,match='provenance mismatch'):
                d.record_teacher_hypothesis('forged',(3,42),forged,turns=(h['user_turn'],))
            adopt(app,'a1',h)
            adopt(app,'a2',app.dialogue('Task 42 comes before task 59.',slot='p2'))
            proof=app.dialogue('typed derivation',action='derive',query=[17,59])
            before=app.journal.db.execute('SELECT COUNT(*) FROM turns').fetchone()
            with pytest.raises(ContractError):
                app.dialogue('Invalid task 17 and task 59.',slot='invalid')
            assert app.journal.db.execute('SELECT COUNT(*) FROM turns').fetchone()==before
        assert len(calls)==3
    with make(path) as app:
        assert app.dialogue('cold typed recall',action='recall',query=[17,59])['record']==proof['record']


def test_derivation_credits_exact_witness_not_all_loaded_premises(tmp_path):
    path=tmp_path/'witness.sqlite'
    data={'one before two':'{"a":1,"b":2}','two before three':'{"a":2,"b":3}',
          'four before five':'{"a":4,"b":5}'}
    with teacher_fixture(data) as (teacher,calls):
        with make(path,teacher,True) as app:
            ids=[adopt(app,'a'+str(i),app.dialogue(t,slot='p'+str(i)))['record']
                 for i,t in enumerate(data)]
            result=app.dialogue('typed derivation',action='derive',query=[1,3])
            assert result['conditional_verified']
            assert result['witness_contract']=='ordered-read-path-v1'
            assert result['witness']==ids[:2]
            ledger=app.dialogue_mode.ledger; access=app.dialogue_mode.access
            for i,rid in enumerate(ids):
                counts=ledger.experience.projection(access,rid)['event_counts']
                assert counts['retrieved']==counts['opportunity']==1 and counts['used']==int(i<2)
                assert counts['causal']==counts['verified_success']==0
            assert set(ids)<=set(ledger.read(result['record'],access).parents)
            before=ledger.db.execute('SELECT * FROM knowledge_experience_v1 ORDER BY event_id').fetchall()
            missing=app.dialogue('unsupported',action='derive',query=[3,1])
            assert not missing['conditional_verified'] and 'witness' not in missing
            for i,rid in enumerate(ids):
                counts=ledger.experience.projection(access,rid)['event_counts']
                assert counts['retrieved']==counts['opportunity']==2 and counts['used']==int(i<2)
            before=ledger.db.execute('SELECT * FROM knowledge_experience_v1 ORDER BY event_id').fetchall()
            ledger.db.set_authorizer(lambda action,t,*args:sqlite3.SQLITE_DENY if action==sqlite3.SQLITE_INSERT and t=='turns' else sqlite3.SQLITE_OK)
            try:
                with pytest.raises(sqlite3.Error):
                    app.dialogue('rollback',action='derive',query=[1,3],expected=result['record'])
            finally:ledger.db.set_authorizer(None)
            assert ledger.db.execute('SELECT * FROM knowledge_experience_v1 ORDER BY event_id').fetchall()==before
            assert not ledger.db.in_transaction
        assert len(calls)==3
    with make(path) as app:
        d=DialogueLearning(app.dialogue_mode.ledger,app.dialogue_mode.access,scope='private:alice',session='default')
        assert d.object(result['record'])[1]['witness']==ids[:2]
        assert app.dialogue('typed recall',action='recall',query=[1,3])['record']==result['record']
        assert app.dialogue_mode.ledger.experience.projection(app.dialogue_mode.access,ids[2])['event_counts']['used']==0
        counts=app.dialogue_mode.ledger.experience.projection(app.dialogue_mode.access,result['record'])['event_counts']
        assert counts['retrieved']==counts['opportunity']==counts['used']==1
