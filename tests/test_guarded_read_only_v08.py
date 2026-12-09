"""Explicit standalone read-only source guard, not a second runtime."""
import sqlite3

import pytest

from vibeweights.abi import ContractError
from vibeweights.context import Action, Op
from vibeweights.environment import Environment, EventLedger, Signal
from vibeweights.knowledge import Access, KnowledgeLedger


OWNER = Access('reader')
GOAL = ('global', 'result')


def put(ledger, value, *, expected=None):
    return ledger.store(OWNER, scope='global', key='source', topic='source',
        values=(value,), source='fixture', status='VERIFIED', expected=expected)


class Reader:
    id = OWNER.expert

    def __init__(self, rid, callback=None):
        self.rid = rid
        self.callback = callback
        self.calls = 0

    def relevant(self, snapshot):
        return True

    def memory_action(self, snapshot, view):
        return None if view.records else Action(Op.READ, record=self.rid)

    def forward_with_memory(self, snapshot, view):
        self.calls += 1
        if self.callback:
            self.callback()
        return [Signal(*GOAL, view.records[0].values)]


def run(ledger, reader, **kw):
    return Environment([reader], {GOAL: lambda s,v: v==(7,)}).run(
        [], GOAL, knowledge=ledger, **kw)


@pytest.mark.parametrize('journal_mode', ['delete', 'wal'])
def test_guard_excludes_competing_source_revision_and_releases(tmp_path, journal_mode):
    path = tmp_path/'ledger.sqlite'
    with KnowledgeLedger(path) as ledger:
        ledger.db.execute('PRAGMA journal_mode='+journal_mode)
        original = put(ledger, 7)
        with KnowledgeLedger(path) as writer:
            writer.db.execute('PRAGMA busy_timeout=0')
            attempts = []
            def compete():
                assert ledger.db.in_transaction
                assert ledger.db.execute('PRAGMA query_only').fetchone()==(1,)
                with pytest.raises(sqlite3.OperationalError, match='locked'):
                    put(writer, 8, expected=original.id)
                attempts.append(True)
            reader = Reader(original.id, compete)
            result = run(ledger, reader, guarded_read_only=True, _trace_memory_forward_views=True)
            assert result['status']=='OK' and result['value']==[7] and not result['faults']
            assert result['read_guard']=='immediate-read-only-v1'
            assert attempts and reader.calls==len(attempts)
            assert all(v['records']==(original.id,) for v in result['memory_forward_views'])
            assert not ledger.db.in_transaction
            assert ledger.db.execute('PRAGMA query_only').fetchone()==(0,)
            assert ledger.current_verified(original.id, OWNER)==original
            replacement = put(writer, 8, expected=original.id)
            assert ledger.current_verified(replacement.id, OWNER).values==(8,)
            with pytest.raises(ContractError):
                ledger.current_verified(original.id, OWNER)
            assert ledger.read(original.id, OWNER).values==(7,)


def test_same_connection_write_is_refused_and_fault_withholds_result(tmp_path):
    with KnowledgeLedger(tmp_path/'ledger.sqlite') as ledger:
        rec = put(ledger, 7)
        before = ledger.db.total_changes
        def write():
            ledger.db.execute("UPDATE knowledge_v1 SET payload='[8]' WHERE id=?", (rec.id,))
        result = run(ledger, Reader(rec.id, write), guarded_read_only=True)
        assert result['status']=='INVALID' and result['value'] is None
        assert result['faults'] and result['read_guard']=='immediate-read-only-v1'
        assert ledger.db.total_changes==before
        assert ledger.current_verified(rec.id, OWNER)==rec
        assert not ledger.db.in_transaction
        assert ledger.db.execute('PRAGMA query_only').fetchone()==(0,)
        assert put(ledger, 9, expected=rec.id).values==(9,)


def test_read_only_guard_rejects_mixed_persistence_and_caller_transaction(tmp_path):
    with KnowledgeLedger(tmp_path/'ledger.sqlite') as ledger:
        rec=put(ledger,7)
        reader=Reader(rec.id)
        with pytest.raises(ContractError, match='standalone guarded'):
            run(ledger,reader,guarded_read_only=True,remember_experts=(reader.id,))
        with pytest.raises(ContractError, match='standalone guarded'):
            run(ledger,reader,guarded_read_only=True,_remember_writer=lambda *a,**k:None)
        with pytest.raises(ContractError, match='guarded read-only policy'):
            run(ledger,reader,guarded_read_only=1)
        events=EventLedger(tmp_path/'events.sqlite')
        try:
            with pytest.raises(ContractError, match='standalone guarded'):
                Environment([reader],{},events).run([],GOAL,knowledge=ledger,guarded_read_only=True)
            assert events.db.execute('SELECT COUNT(*) FROM environment_runs').fetchone()==(0,)
        finally:
            events.close()
        ledger.db.execute('BEGIN')
        try:
            with pytest.raises(ContractError,match='idle writable ledger'):
                run(ledger,reader,guarded_read_only=True)
            assert ledger.db.in_transaction
        finally:
            ledger.db.rollback()
        ledger.db.execute('PRAGMA query_only=ON')
        try:
            with pytest.raises(ContractError,match='idle writable ledger'):
                run(ledger,reader,guarded_read_only=True)
            assert ledger.db.execute('PRAGMA query_only').fetchone()==(1,)
        finally:
            ledger.db.execute('PRAGMA query_only=OFF')
        assert reader.calls==0
        with pytest.raises(ContractError,match='standalone guarded'):
            Environment([reader],{}).run([],GOAL,guarded_read_only=True)


def test_input_error_releases_guard_and_default_shape_unchanged(tmp_path):
    with KnowledgeLedger(tmp_path/'ledger.sqlite') as ledger:
        rec=put(ledger,7)
        with pytest.raises(ContractError,match='goal must not be a supplied fact'):
            Environment([Reader(rec.id)],{}).run([Signal(*GOAL,(7,))],GOAL,
                knowledge=ledger,guarded_read_only=True)
        assert not ledger.db.in_transaction
        assert ledger.db.execute('PRAGMA query_only').fetchone()==(0,)
        ordinary=run(ledger,Reader(rec.id))
        guarded=run(ledger,Reader(rec.id),guarded_read_only=True)
        assert ordinary['status']==guarded['status']=='OK'
        assert 'read_guard' not in ordinary
        assert guarded.pop('read_guard')=='immediate-read-only-v1'
        assert ordinary==guarded


def test_busy_guard_does_not_invoke_expert(tmp_path):
    path=tmp_path/'ledger.sqlite'
    with KnowledgeLedger(path) as ledger, KnowledgeLedger(path) as writer:
        rec=put(ledger,7)
        reader=Reader(rec.id)
        ledger.db.execute('PRAGMA busy_timeout=0')
        writer.db.execute('BEGIN IMMEDIATE')
        try:
            with pytest.raises(sqlite3.OperationalError,match='locked'):
                run(ledger,reader,guarded_read_only=True)
            assert reader.calls==0 and writer.db.in_transaction
            assert not ledger.db.in_transaction
            assert ledger.db.execute('PRAGMA query_only').fetchone()==(0,)
        finally:
            writer.db.rollback()
