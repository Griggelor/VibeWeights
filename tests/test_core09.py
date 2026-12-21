import json
import sqlite3
import zlib

import pytest

from vibeweights.abi import ContractError
from vibeweights.core09 import compact_evidence, compare_compaction, measure_evidence_impact, revalidate_compact
from vibeweights.knowledge import KnowledgeLedger
from vibeweights.lesson_de import Lesson
from vibeweights.revision08 import RevisionBook, Witness


def add(book, key, value, kind='sign', until=10):
    f = Lesson('teach', 'Nord', kind, key, value)
    return book.teach((Witness('one', 'sourceone', f, 0), Witness('two', 'sourcetwo', f, 0)),
                      tick=1, until=until)


def test_intervention_copy_and_graph(tmp_path):
    with KnowledgeLedger(tmp_path / 'db') as ledger:
        book = RevisionBook(ledger, 'archive')
        a = add(book, 'Ada', 'Stern')
        b = add(book, 'Stern', 'Tal', 'standard')
        other = add(book, 'Ben', 'See')
        book.compose(a, b, tick=1)
        queries = (('root', 'dependent', 'Nord', ('sign',), 'Ada'),
                   ('path', 'dependent', 'Nord', ('sign', 'standard'), 'Ada'),
                   ('other', 'rare', 'Nord', ('sign',), 'Ben'))
        before = ledger.db.execute('SELECT * FROM knowledge_v1 ORDER BY id').fetchall()
        report = measure_evidence_impact(book, a, queries, tick=1)
        assert report['groups']['dependent']['changed'] == 2
        assert report['groups']['rare']['changed'] == 0
        assert all(g['prediction_errors'] == 0 and g['restored'] == g['queries']
                   for g in report['groups'].values())
        assert ledger.db.execute('SELECT * FROM knowledge_v1 ORDER BY id').fetchall() == before
        assert measure_evidence_impact(book, other, queries, tick=1)['groups']['rare']['changed'] == 1


def test_archive_lossless_and_never_resurrects(tmp_path):
    with KnowledgeLedger(tmp_path / 'db') as ledger:
        book = RevisionBook(ledger, 'archive')
        a = add(book, 'Ada', 'Stern')
        b = add(book, 'Stern', 'Tal', 'standard', until=4)
        derived = book.compose(a, b, tick=1)
        archive = compact_evidence(book, tick=1)
        report = compare_compaction(book, tick=1)
        assert report['compact']['bytes'] == len(archive)
        assert report['compact']['lost'] == 0 and report['naive']['lost'] == 2
        assert len(revalidate_compact(book, archive, tick=1)['records']) == 3
        assert set(revalidate_compact(book, archive, tick=4)['stale']) == {b, derived}
        book.withdraw(a, tick=5)
        assert set(revalidate_compact(book, archive, tick=5)['stale']) == {a, b, derived}
        with pytest.raises(ContractError):
            revalidate_compact(book, archive, tick=1)
        assert book.pending(5) == {derived: (a, b)}


def test_revised_and_tampered_archives(tmp_path):
    with KnowledgeLedger(tmp_path / 'db') as ledger:
        book = RevisionBook(ledger, 'archive')
        old = add(book, 'Ada', 'Stern')
        archive = compact_evidence(book, tick=1)
        payload = json.loads(zlib.decompress(archive))
        payload['records'][0]['data']['value'] = 'Fake'
        changed = zlib.compress(json.dumps(payload).encode())
        assert revalidate_compact(book, changed, tick=1)['stale'] == [old]
        f = Lesson('teach', 'Nord', 'sign', 'Ada', 'Mond')
        book.teach((Witness('one', 'sourceone', f, 0), Witness('two', 'sourcetwo', f, 0)),
                   tick=2, until=10, expected=old)
        assert revalidate_compact(book, archive, tick=2)['stale'] == [old]
        with pytest.raises(ContractError):
            revalidate_compact(book, b'broken', tick=2)
        with pytest.raises(ContractError):
            revalidate_compact(RevisionBook(ledger, 'other'), archive, tick=2)


def test_two_worlds_and_isolated_expiry_and_withdrawal(tmp_path):
    with KnowledgeLedger(tmp_path / 'db') as ledger:
        book = RevisionBook(ledger, 'archive')
        nord = add(book, 'Ada', 'Stern')
        f = Lesson('teach', 'Sued', 'sign', 'Ada', 'Mond')
        sued = book.teach((Witness('one', 'sourceone', f, 0), Witness('two', 'sourcetwo', f, 0)),
                          tick=1, until=3)
        archive = compact_evidence(book, tick=1)
        q = (('north', 'dependent', 'Nord', ('sign',), 'Ada'),
             ('south', 'rare', 'Sued', ('sign',), 'Ada'))
        result = measure_evidence_impact(book, nord, q, tick=1)
        assert result['answers']['north']['restored'] == 'Stern'
        assert result['answers']['south']['restored'] == 'Mond'
        assert result['groups']['rare']['changed'] == 0
        assert revalidate_compact(book, archive, tick=3)['stale'] == [sued]
        book.withdraw(nord, tick=4)
        assert revalidate_compact(book, archive, tick=4)['stale'] == [nord, sued]
        assert not revalidate_compact(book, archive, tick=4)['records']
        with pytest.raises(ContractError):
            measure_evidence_impact(book, nord, q, tick=4)
        with pytest.raises(ContractError):
            measure_evidence_impact(book, sued, q, tick=4)


def test_rejects_trailing_streams_and_decompression_overflow(tmp_path):
    with KnowledgeLedger(tmp_path / 'db') as ledger:
        book = RevisionBook(ledger, 'archive')
        add(book, 'Ada', 'Stern')
        archive = compact_evidence(book, tick=1)
        with pytest.raises(ContractError):
            revalidate_compact(book, archive + b'extra', tick=1)
        with pytest.raises(ContractError):
            revalidate_compact(book, archive + archive, tick=1)
        with pytest.raises(ContractError):
            revalidate_compact(book, zlib.compress(b' ' * (16 * 1024 * 1024 + 1)), tick=1)
