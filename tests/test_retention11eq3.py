from dataclasses import replace
from hashlib import sha256
import json
import unittest

from vibeweights.demand11eo import Workshop
from vibeweights.discovery11eq import Experience, confirm, propose
from vibeweights.retention11eq3 import pack, restore
from vibeweights.world11eh import Router, School


def row(text, term=None, source='a'):
    return Experience(text, 'spark', term, source)


def digest(payload):
    return sha256(payload).hexdigest()


class Retention(unittest.TestCase):
    def setUp(self):
        router = Router.fit([('hill sky', 'land'), ('hill high', 'land'),
                             ('sea wave', 'bay'), ('sea deep', 'bay')])
        w = Workshop.empty(School('quiz', router, ('artist', 'doctor'),
                                  ('spark',), ('a', 'b', 'c')))
        self.base = w.revise(w.pin, 'quiz', 'land', 'a', 'spark', 1, 'artist')
        self.rows = [row('hill pine tree', 'doctor'), row('pine leaf', 'doctor', 'b'),
                     row('hold still'), row('pending review', source='b')]
        self.checks = [row('pine wood', 'doctor', 'c'), row('hill path', 'artist', 'c'),
                       row('hill hold still', source='c'), row('review pending pine', source='c')]
        self.raw = pack(self.base, self.rows, self.checks, [(2, 3)])

    def test_replay_drift_losing_rejection_patterns(self):
        from unittest.mock import patch
        def damaged(*args):
            return replace(confirm(*args), denied=())
        with patch('vibeweights.retention11eq3.confirm', side_effect=damaged):
            with self.assertRaises(ValueError):
                restore(self.raw, digest(self.raw), self.base.pin)

    def test_lossless_replay_and_undo(self):
        restored = restore(self.raw, digest(self.raw), self.base.pin)
        self.assertEqual(restored.rollback().council.pack(), self.base.council.pack())
        for text in ('still pine hold red', 'review hill pending now'):
            self.assertEqual(restored.ask('quiz', text, 'spark').reason, 'withheld')
        self.assertEqual(restored.ask('quiz', 'pine review scheduled', 'spark').answer, 'doctor')
        self.assertEqual(restored.ask('quiz', 'pending hill', 'spark').answer, 'artist')
        with self.assertRaises(ValueError):
            restored.ask('wrong', 'pending review', 'spark')
        self.assertEqual(restored.rollback().council.ask('quiz', 'review hill pending now',
                                                        'spark', 'artist', 'doctor').answer, 'artist')

    def test_both_pins_and_canonical_encoding(self):
        for raw, pin, parent in [(self.raw, '0'*64, self.base.pin),
                                 (self.raw, digest(self.raw), '1'*64),
                                 (self.raw[:-1], digest(self.raw), self.base.pin),
                                 (self.raw+b' ', digest(self.raw+b' '), self.base.pin)]:
            with self.assertRaises(ValueError):
                restore(raw, pin, parent)

    def test_semantic_damage_even_with_new_digest(self):
        for mutate in (lambda d: d['checks'].pop(),
                       lambda d: d['checks'][-1].__setitem__(3, 'a'),
                       lambda d: d['checks'][-1].__setitem__(0, 'pending review unknown'),
                       lambda d: d['checks'][-1].__setitem__(0, 'pine pending review hold still'),
                       lambda d: d['training'][-1].__setitem__(2, 'artist'),
                       lambda d: d.update(active='0'*64),
                       lambda d: d.update(links=[]),
                       lambda d: d.update(links=[[2, 3], [2, 3]]),
                       lambda d: d.update(links=[[3, 2]]),
                       lambda d: d.update(links=[[True, 3]]),
                       lambda d: d.update(links=[[1, 3]]),
                       lambda d: d.update(unknown=True)):
            data = json.loads(self.raw)
            mutate(data)
            changed = json.dumps(data, sort_keys=True, separators=(',', ':')).encode()
            with self.assertRaises(ValueError):
                restore(changed, digest(changed), self.base.pin)

    def test_unrelated_and_conflicting_checks(self):
        for probe in [row('review pending', source='c'), row('pine pending review', 'doctor', 'c'),
                      row('pending review new', source='c')]:
            with self.assertRaises(ValueError):
                pack(self.base, self.rows, self.checks[:-1]+[probe], [(2, 3)])
        with self.assertRaises(ValueError):
            pack(self.base, self.rows, [replace(r, origin='b') for r in self.checks], [(2, 3)])

    def test_rejection_masks_a_positive_check_on_fully_verified_heads(self):
        rows = [row('hill pine oak tree', 'doctor'), row('oak pine leaf', 'doctor', 'b'),
                *self.rows[2:]]
        checks = [*self.checks, row('oak forest', 'doctor', 'c')]
        proposal = propose(self.base, 'quiz', rows)
        valid = confirm(proposal, 'quiz', checks)
        self.assertEqual(valid.status, 'accepted')
        self.assertEqual(valid.ask('quiz', 'hill pine oak tree', 'spark').reason, 'conflict')
        positive = row('review pending pine new', 'doctor', 'c')
        self.assertEqual(valid.active.council.ask('quiz', positive.text, 'spark',
                                                  'artist', 'doctor').answer, 'doctor')
        self.assertEqual(valid.ask('quiz', positive.text, 'spark').reason, 'withheld')
        contradicted = checks + [positive]
        denied = confirm(proposal, 'quiz', contradicted)
        self.assertEqual(denied.status, 'contradictory_rejection')
        self.assertIs(denied.active, self.base)
        training_conflict = [*rows, row('pending oak pine review', 'doctor', 'b')]
        self.assertEqual(confirm(propose(self.base, 'quiz', training_conflict), 'quiz', checks).status,
                         'contradictory_rejection')
        with self.assertRaises(ValueError):
            pack(self.base, rows, contradicted, [(2, 3)])
        legacy = json.loads(pack(self.base, rows, checks, [(2, 3)]))
        legacy['checks'].append([positive.text, 'spark', 'doctor', 'c', None])
        raw = json.dumps(legacy, sort_keys=True, separators=(',', ':')).encode()
        with self.assertRaises(ValueError):
            restore(raw, digest(raw), self.base.pin)

    def test_detached_head_cannot_be_a_parent(self):
        restored = restore(self.raw, digest(self.raw), self.base.pin)
        self.assertEqual(restored.ask('quiz', 'review hill pending now', 'spark').reason, 'withheld')
        detached = restored.active
        self.assertEqual(detached.council.ask('quiz', 'review hill pending now', 'spark',
                                               'artist', 'doctor').answer, 'artist')
        rows = [row('cedar tree', 'doctor'), row('cedar leaf', 'doctor', 'b'),
                row('await instructions')]
        checks = [row('cedar wood', 'doctor', 'c'), row('hill path', 'artist', 'c'),
                  row('hill await instructions', source='c')]
        self.assertTrue(pack(restored.rollback(), rows, checks))
        with self.assertRaisesRegex(ValueError, 'EQ parent'):
            propose(detached, 'quiz', rows)
        with self.assertRaisesRegex(ValueError, 'EQ parent'):
            pack(detached, rows, checks)

    def test_real_process_roundtrip(self):
        from scripts.retain11eq3 import run
        report = run()
        self.assertEqual((report['restored'], report['answers']), (16, 272))
        old, new = (report['arms'][k] for k in ('original', 'expanded'))
        self.assertEqual(new['responses']-old['responses'], 32)
        self.assertEqual(old['scores']['alternative'], {'wrong': 32})
        self.assertEqual(new['scores']['alternative'], {'withheld': 32})
        self.assertEqual(new['scores']['retained'], {'correct': 24})
        self.assertEqual(new['scores']['harmless'], {'correct': 32})
        self.assertEqual(new['scores']['unrelated'], {'lost': 16})
        self.assertEqual(new['scores']['unseen'], {'wrong': 16})
