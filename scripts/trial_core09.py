"""Deterministic PT09 intervention and compact archive demonstration."""
import json
from pathlib import Path
import tempfile

from vibeweights.core09 import compact_evidence, compare_compaction, measure_evidence_impact, revalidate_compact
from vibeweights.knowledge import KnowledgeLedger
from vibeweights.lesson_de import Lesson
from vibeweights.revision08 import RevisionBook, Witness, check


def witnesses(key, value, kind='sign', world='Nord'):
    fact = Lesson('teach', world, kind, key, value)
    return (Witness('reader', 'report', fact, 0), Witness('checker', 'sensor', fact, 0))


def fixture(book):
    a = book.teach(witnesses('Ada', 'Stern'), tick=1, until=12)
    b = book.teach(witnesses('Stern', 'Tal', 'standard'), tick=1, until=12)
    c = book.teach(witnesses('Tal', 'Wald', 'express'), tick=1, until=12)
    other = book.teach(witnesses('Ben', 'Mond'), tick=1, until=12)
    rare = book.teach(witnesses('Clara', 'See'), tick=1, until=7)
    book.teach(witnesses('Ada', 'Hafen', world='Sued'), tick=1, until=12)
    x = book.compose(a, b, tick=1)
    z = book.compose(x, c, tick=1)
    queries = (('root', 'dependent', 'Nord', ('sign',), 'Ada'),
               ('two', 'dependent', 'Nord', ('sign', 'standard'), 'Ada'),
               ('three', 'dependent', 'Nord', ('sign', 'standard', 'express'), 'Ada'),
               ('other', 'independent', 'Nord', ('sign',), 'Ben'),
               ('rare', 'rare', 'Nord', ('sign',), 'Clara'),
               ('other_world', 'independent', 'Sued', ('sign',), 'Ada'))
    return a, other, rare, x, z, queries


def run():
    with tempfile.TemporaryDirectory() as tmp:
        with KnowledgeLedger(Path(tmp) / 'core.db') as ledger:
            book = RevisionBook(ledger, 'archive')
            a, other, rare, x, z, queries = fixture(book)
            experiments = [measure_evidence_impact(book, rid, queries, tick=1)
                           for rid in (a, other, rare)]
            counts = [sum(g['changed'] for g in result['groups'].values()) for result in experiments]
            check(counts == [3, 1, 1], 'unexpected intervention reach')
            check(all(g['prediction_errors'] == 0 and g['restored'] == g['queries']
                      for result in experiments for g in result['groups'].values()), 'intervention mismatch')
            sizes = compare_compaction(book, tick=1)
            archive = compact_evidence(book, tick=1)
            before = revalidate_compact(book, archive, tick=1)
            book.withdraw(a, tick=2)
            withdrawn = revalidate_compact(book, archive, tick=2)
            after_withdrawal = measure_evidence_impact(book, rare, queries, tick=2)
            expired = revalidate_compact(book, archive, tick=7)
            after_expiry = measure_evidence_impact(book, other, queries, tick=7)
            check(after_withdrawal['answers']['three']['baseline'] is None and
                  after_expiry['answers']['rare']['baseline'] is None and
                  after_expiry['answers']['other_world']['restored'] == 'Hafen', 'repeat or world mixup')
            check(set(withdrawn['stale']) == {a, x, z}, 'withdrawal revalidation')
            check(set(expired['stale']) == {a, rare, x, z}, 'expiry revalidation')
            return {'interventions': experiments, 'after_withdrawal': after_withdrawal,
                    'after_expiry': after_expiry, 'comparison': sizes,
                    'revalidation': {'initial_valid': len(before['records']),
                                     'withdrawn_stale': withdrawn['stale'],
                                     'expired_stale': expired['stale']}}


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True, separators=(',', ':')))
