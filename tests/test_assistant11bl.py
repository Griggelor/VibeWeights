"""Independent checks for BL, including rejected state and delayed writes."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile
from unittest import TestCase
from unittest.mock import patch

from assistant11bl import PROFILES, isolated, trial, world
from study11bi2 import parameters
from vibeweights.assistant11bl import Notebook


def reply(payload, offset=0):
    data = json.loads(payload)
    data['value'] = 10 + data['tariff'] + offset
    return json.dumps(data, sort_keys=True, separators=(',', ':')).encode()


class AssistantBL(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.params = parameters()

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)/'private.db'

    def book(self, mode=None, **kw):
        book = Notebook(self.path, create=mode, **kw)
        self.addCleanup(book.close)
        if mode:
            for name in PROFILES:
                book.set_profile(name, 'plain', expected=0)
        return book

    def solve(self, book, x=10, profile=0):
        return book.solve(PROFILES[profile], x, 20, 4, *self.params)

    def test_isolated_revoke_rebuild_and_surviving_labels(self):
        b = self.book('weights')
        for x in range(8):
            b.consult(x, lambda q: reply(q, 20 if json.loads(q)['tariff']%2 else 0))
        old = self.solve(b)
        self.assertEqual(old.value, 4)
        self.assertTrue(b.current(PROFILES[0], old))
        self.assertEqual(old.evidence, (('a',1),('b',1),('check',1)))
        b.advance('b', expected=1, live=False)
        self.assertFalse(b.current(PROFILES[0], old))
        b.close()
        rows, _ = isolated(self.path, self.params, [(10, 20)], True)
        self.assertEqual(rows, [['weights',20,0,'0']]*2)
        b = self.book()
        live = self.solve(b)
        self.assertEqual(live.evidence, (('a',1),('check',1)))
        self.assertFalse(b.current(PROFILES[0], old))
        self.assertIsNone(b.consult(3, self.fail))
        with self.assertRaises(ValueError):
            b.advance('b', expected=1, live=True)
        b.advance('b', expected=2, live=True)
        self.assertEqual(live, self.solve(b))
        self.assertFalse(b.current(PROFILES[0], old))
        b.advance('check', expected=1, live=False)
        self.assertFalse(b.current(PROFILES[0], live))
        self.assertEqual(b.db.execute('SELECT count(*) FROM lesson').fetchone()[0], 0)
        self.assertEqual(isolated(self.path, self.params, [(10,20)], True)[0], [None, None])
        self.assertEqual(b.solve(PROFILES[1], 10, 20, 0, *self.params).origin, 'local')

    def test_notes_revision_and_replay_stale_response(self):
        b = self.book('notes')
        for x in (10, 11):
            b.consult(x, reply)
        odd, even = self.solve(b, 11), self.solve(b)
        b.advance('a', expected=1, live=True)
        self.assertIsNone(self.solve(b))
        self.assertFalse(b.current(PROFILES[0], even))
        self.assertTrue(b.current(PROFILES[0], odd))
        def stale(q):
            return reply(q.replace(b'"revision":2', b'"revision":1'))
        self.assertIsNone(b.consult(10, stale))
        self.assertEqual(b.consult(10, lambda q: reply(q, 5)), 25)
        self.assertEqual(self.solve(b).value, 4)
        with self.assertRaises(ValueError):
            b.consult(10, reply)
        self.assertEqual(self.solve(b).threshold, 25)

    def test_late_commit_and_atomic_rebuild(self):
        b, other = self.book('weights'), self.book()
        def late(q):
            if json.loads(q)['source'] == 'check':
                other.advance('a', expected=1, live=True)
            return reply(q)
        self.assertIsNone(b.consult(2, late))
        for x in (1, 3, 5):
            b.consult(x, reply)
        old = self.solve(b)
        with patch.object(b, '_refit', side_effect=RuntimeError), self.assertRaises(RuntimeError):
            b.advance('b', expected=1, live=False)
        self.assertEqual(old, self.solve(other))
        self.assertEqual(other.db.execute('SELECT count(*) FROM lesson').fetchone()[0], 3)
        other.advance('b', expected=1, live=False)
        self.assertIsNone(self.solve(b))

    def test_profile_isolation_and_stale_editor(self):
        b = self.book('notes')
        b.consult(10, reply)
        a, other = self.solve(b), self.solve(b, profile=1)
        self.assertFalse(b.current(PROFILES[1], a))
        b.set_profile(PROFILES[0], 'json', expected=1)
        self.assertFalse(b.current(PROFILES[0], a))
        updated = self.solve(b)
        self.assertEqual(updated.rendered, '{"answer": 0}')
        b.set_profile(PROFILES[0], None, expected=2)
        b.close()
        b = self.book()
        self.assertIsNone(self.solve(b))
        self.assertEqual(other, self.solve(b, profile=1))
        with self.assertRaises(ValueError):
            b.set_profile(PROFILES[0], 'json', expected=2)
        b.set_profile(PROFILES[0], 'json', expected=3)
        self.assertFalse(b.current(PROFILES[0], updated))

    def test_private_and_public_boundaries(self):
        b = self.book('weights')
        sent = []
        def ask(q):
            sent.append(q)
            return reply(q)
        with patch('socket.socket', side_effect=AssertionError):
            for x in (True, 1., -1, 64, PROFILES[0]):
                with self.assertRaises(ValueError):
                    b.consult(x, ask)
            self.assertFalse(sent)
            b.consult(4, ask)
        self.assertEqual(sent, [b'{"op":"threshold","revision":1,"source":"a","tariff":4}',
                                b'{"op":"threshold","revision":1,"source":"check","tariff":4}'])
        b.set_profile(PROFILES[0], None, expected=1)
        b.consult(4, ask)
        self.assertEqual(sent[:2], sent[2:])
        with closing(Notebook(self.path, offline=True)) as reader:
            with self.assertRaises(sqlite3.DatabaseError):
                reader.db.execute('SELECT x FROM lesson').fetchall()

    def test_faults_and_correlated_failure(self):
        b = self.book('notes')
        for error in (TimeoutError, PermissionError):
            def broken(q):
                raise error
            self.assertIsNone(b.consult(10, broken))
        for wrong in (True, b'error', b'{"value":true}', b'{"value": 20}', b'null',
                      b'{"value":20,"value":20}', b'{"value":NaN}'):
            self.assertIsNone(b.consult(10, lambda q: wrong))
        for side in ('a', 'check'):
            self.assertIsNone(b.consult(10, lambda q: reply(q, 2 if json.loads(q)['source']==side else 0)))
        self.assertIsNone(self.solve(b))
        # Two copies of a wrong public fact are still wrong.
        self.assertEqual(b.consult(10, lambda q: reply(q, 2)), 22)
        self.assertEqual(self.solve(b).value, 4)

    def test_equal_budget_and_gold_free_inference(self):
        lessons, held, _, _ = world(31)
        self.assertEqual(len(set(lessons+held)), 64)
        notes, wire = trial('notes', 31, self.params)
        model, other = trial('weights', 31, self.params)
        self.assertEqual(wire, other)
        self.assertEqual(len(wire), 64)
        self.assertEqual(sum(sum(map(len, pair)) for pair in wire),
                         sum(c['outgoing']+c['incoming'] for c in model['cost'].values()))
        self.assertNotIn('PRIVATE-', str((wire, notes, model)))
        self.assertEqual(notes['snapshots']['8']['new']['open'], 64)
        self.assertEqual(notes['snapshots']['8']['old']['correct'], 64)
        self.assertEqual(model['snapshots']['0']['new']['open'], 64)
        final = model['snapshots']['8']
        self.assertEqual(final['origins'], {'weights':128})
        self.assertGreater(final['new']['threshold_exact'], 0)
        self.assertGreater(final['new']['threshold_wrong'], 0)

    def test_new_note_supersedes_neighbor_and_private_revocation(self):
        b = self.book('nearest')
        b.consult(0, reply)
        old = self.solve(b, 11)
        self.assertEqual(old.value, 0)
        b.consult(11, reply)
        self.assertFalse(b.current(PROFILES[0], old))
        self.assertEqual(self.solve(b, 11).value, 4)
        b.set_profile(PROFILES[0], None, expected=1)
        b.close()
        self.assertNotIn(b'PRIVATE-TEST-', self.path.read_bytes())

    def test_offline_refuses_before_callback_and_midpoint_revocation(self):
        b = self.book('weights')
        with closing(Notebook(self.path, offline=True)) as reader:
            with self.assertRaises(PermissionError):
                reader.consult(2, self.fail)
        sent = []
        def intervene(q):
            sent.append(q)
            b.advance('check', expected=1, live=False)
            return reply(q)
        self.assertIsNone(b.consult(2, intervene))
        self.assertEqual(len(sent), 1)

    def test_hybrid_exact_first_and_confidence_after_revocation(self):
        b = self.book('hybrid')
        for x in range(16):
            b.consult(x, lambda q: reply(q, 4 if json.loads(q)['tariff']==10 else 0))
        note = self.solve(b)
        self.assertEqual((note.origin, note.threshold, note.value), ('notes', 24, 4))
        # Unseen 16 predicts 26. Largest calibration residual is 4.
        for basket, expected in ((21,4), (22,None), (29,None), (30,0)):
            out = b.solve(PROFILES[0], 16, basket, 4, *self.params)
            if expected is None:
                self.assertIsNone(out)
            else:
                self.assertEqual((out.origin, out.value), ('estimate', expected))
        b.advance('b', expected=1, live=False)
        self.assertFalse(b.current(PROFILES[0], out))
        self.assertTrue(b.current(PROFILES[0], note))
        b.close()
        b = self.book()
        self.assertIsNone(b.solve(PROFILES[0], 16, 30, 4, *self.params))
        self.assertEqual(self.solve(b), note)

    def test_same_transcript_can_support_opposite_quotes(self):
        first = list(range(10, 74))
        second = first.copy()
        second[20] = 40
        b = self.book('hybrid')
        for x in range(16):
            self.assertEqual(first[x], second[x])
            b.consult(x, reply)
        out = b.solve(PROFILES[0], 20, 35, 4, *self.params)
        self.assertEqual((out.origin, out.value), ('estimate', 0))
        self.assertTrue(first[20] <= 35 < second[20])

    def test_scoring_rejects_malformed_results_and_unexpected_fallback(self):
        from assistant11bl import evaluate
        for bad in (['weights',12,False,'{"answer": 0}'], ['weights',True,0,'0'],
                    ['weights',12,4,'4'], ['notes',12,0,'0'], ['invalid',12,0,'0']):
            with self.assertRaises(AssertionError):
                evaluate([bad, None], [(0,20)], [0], [12], [], [], False, 'weights')

    def test_move_one_unseen_exception_within_the_same_family(self):
        from assistant11bl import Station
        lessons, held, values, specials = world(134)
        # Given the increasing base and rounded values at 0 and 2, the -9
        # exception at index 1 must have underlying value 24 (observed 15).
        self.assertEqual(values[:3], [24, 15, 25])
        self.assertIn(1, specials)
        self.assertIn(1, held)
        self.assertEqual(len(specials), 8)
        b = self.book('hybrid')
        teacher = Station(values)
        for x in lessons:
            b.consult(x, teacher)
        for x, basket in ((56,64), (61,69)):
            self.assertIn(x, held)
            self.assertNotIn(x, specials)
            alternative = values.copy()
            alternative[1] = 24
            alternative[x] += 9
            shifted = Station(alternative)
            for request, response in teacher.wire:
                self.assertEqual(shifted(request), response)
            out = b.solve(PROFILES[0], x, basket, 4, *self.params)
            self.assertEqual((out.origin, out.value), ('estimate', 0))
            self.assertTrue(values[x] <= basket < alternative[x])
