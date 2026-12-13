import sqlite3
from pathlib import Path
import pytest
from vibeweights.application import Application
from vibeweights.abi import ContractError
from vibeweights.semantic_dialogue import NAMESPACE
from vibeweights.dialogue_learning import DialogueLearning
ROOT=Path(__file__).resolve().parents[1]
WORLD='velmora-fiction'
Q=dict(subject='Emergency lantern at Velmora harbor',relation='hangs')
A={**Q,'value':'above the eastern stairwell'}
B={**Q,'value':'inside the western boathouse'}
def open_app(path,owner='alice'):
    return Application(ROOT,journal_path=path,dialogue_owner=owner)
def propose(app,f,expected=None,session='learning'):
    return app.semantic_fact('In our fictional harbor, '+f['subject']+' '+f['relation']+' '+f['value']+'.',
        session=session,world=WORLD,action='propose',fact=f,expected=expected)
def adopt(app,p,expected=None,session='learning'):
    return app.semantic_fact('I explicitly adopt this exact statement in our fictional world.',
        session=session,world=WORLD,action='adopt',proposal_id=p['record'],expected=expected)
def recall(app,world=WORLD,session='new-conversation'):
    return app.semantic_fact('Where should I look for the emergency light when I arrive at the harbor?',
        session=session,world=world,action='recall',query=Q)
def test_language_fact_revision_cross_session_cold(tmp_path):
    path=tmp_path/'journal.sqlite'
    with open_app(path) as app:
        h=propose(app,A)
        assert h['status']=='HYPOTHESIS' and not h['verified']
        assert recall(app)['status']=='UNKNOWN'
        a=adopt(app,h)
        assert a['status']=='SCOPED_ASSUMPTION' and not a['verified']
        assert a['statement']==A
        assert app.journal.history('learning')[-1]['response']==a
        assert app.learning.answer('learning',a['answer_id'])[1]==a
    with open_app(path) as app:
        assert recall(app)['statement']==A
        assert recall(app,world='different-fiction')['status']=='UNKNOWN'
        h2=propose(app,B,expected=a['record'])
        assert recall(app)['statement']==A
        with pytest.raises(ContractError):adopt(app,h2)
        b=adopt(app,h2,expected=a['record'])
        assert b['statement']==B
        assert recall(app)['statement']==B
        with pytest.raises(ContractError):app.dialogue_mode.ledger.current_verified(a['record'],app.dialogue_mode.access)
        with pytest.raises(ContractError):adopt(app,h,expected=a['record'])
    with open_app(path) as app:
        assert recall(app)['statement']==B
        result=app.semantic_fact('I withdraw this fictional claim.',world=WORLD,action='withdraw',query=Q,expected=b['record'])
        assert result['status']=='WITHDRAWN'
        assert recall(app)['status']=='UNKNOWN'
    with pytest.raises(ContractError,match='owner mismatch'):open_app(path,'bob')
def test_atomic_rollback_and_source_integrity(tmp_path):
    with open_app(tmp_path/'journal.sqlite') as app:
        p=propose(app,A);db=app.journal.db
        tables=('knowledge_v1','dialogue_objects_v1','knowledge_heads_v1','answer_v05','turns')
        def snapshot():return [db.execute('SELECT * FROM '+x).fetchall() for x in tables]
        before=snapshot()
        db.set_authorizer(lambda action,t,*args:sqlite3.SQLITE_DENY if action==sqlite3.SQLITE_INSERT and t=='turns' else sqlite3.SQLITE_OK)
        try:
            with pytest.raises(sqlite3.Error):adopt(app,p)
        finally:db.set_authorizer(None)
        assert snapshot()==before and not db.in_transaction
        a=adopt(app,p)
        with db:db.execute("UPDATE dialogue_objects_v1 SET sha=? WHERE id=?",('0'*64,p['record']))
        with pytest.raises(ContractError,match='integrity'):recall(app)
def test_invalid_and_unapproved_inputs(tmp_path):
    with open_app(tmp_path/'journal.sqlite') as app:
        for f in ({**A,'value':'\x00'},{**A,'other':'global'},{**A,'value':''}):
            with pytest.raises(ContractError):propose(app,f)
        h=propose(app,A)
        with pytest.raises(ContractError):app.semantic_fact('Adopt.',world='wrong',action='adopt',proposal_id=h['record'])
        with pytest.raises(ContractError):recall(app,session=NAMESPACE)
        assert recall(app)['status']=='UNKNOWN'
