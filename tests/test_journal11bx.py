"""Revision consistency, real BW decisions, recovery and local fail-stop checks."""
from dataclasses import replace
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from vibeweights.capsule11bo import export_head
from vibeweights.expert11bn import Specialist
from vibeweights.population11bn import Population
from vibeweights.routing11bt import bind
from vibeweights.sensor11bm import Sensor
from vibeweights.team11bw import Team


def founder(marker=0):
    arrays = [np.zeros(s, np.float32) for s in ((480, 80), 80, (80, 10), 10)]
    arrays[-1][0] = marker
    return Population(Sensor(tuple(arrays))).encode()


def packet(digit, feature, threshold=.5, marker=0):
    p = Population.decode(founder(marker))
    weights = Sensor((*p.base.weights[:3], np.eye(10, dtype=np.float32)[digit]))
    gate = np.zeros(481, dtype=np.float32)
    gate[feature] = 1
    key = p.add(Specialist(p.base, weights, gate))
    return export_head(p, key), bind('bias', p.encode(), np.asarray(threshold, '<f4').tobytes())


def child(path, body):
    # No inherited interpreter, open connections or model objects.
    src = Path(__file__).resolve().parents[1] / 'src'
    preamble = """
import os, sys
sys.path.insert(0, sys.argv[1])
from vibeweights.journal11bx import Journal
db = Journal(sys.argv[2])
"""
    return subprocess.run([sys.executable, '-IB', '-c', preamble + body, str(src), str(path)],
                          capture_output=True, timeout=20)


class RevisionTests(unittest.TestCase):
    def setUp(self):
        from vibeweights import journal11bx as bx
        self.bx = bx
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)/'study.db'
        self.db = bx.Journal.create(self.path, founder(), core=b'fixed', profile=b'local')
        self.empty = self.db.read()
        self.a = self.db.enroll('A', *packet(1, 0), 'first', self.empty.token)
        self.c = self.db.enroll('C', *packet(3, 1), 'prior', self.a.token)
        self.offer = self.c.offer('A', *packet(2, 0), 'second')
        self.audio = np.zeros((60, 480))
        self.audio[:, 0] = 1.
        self.audio[:, 10] = np.arange(60)
        self.votes = np.eye(10)[[1]*25 + [2]*35]
        self.reserve = np.eye(2, 480, k=1)

    def apply(self, offer=None):
        return self.db.consider(offer or self.offer, self.audio, self.votes, self.reserve)

    def test_selective_revert_from_new_process(self):
        self.assertIsNone(self.empty.team)
        trial, key = self.bx.preview(self.c, self.offer)
        active, result = self.apply()
        self.assertTrue(result['accept'])
        self.assertEqual((0, 25, 35), (result['absent'], result['old'], result['new']))
        self.assertEqual(active.team, trial)
        self.assertIn(('A', 2, key), active.members)
        later = self.db.enroll('B', *packet(4, 2), 'later', active.token)
        with self.assertRaises(ValueError):
            self.db.revert('A', 2, active.token)
        run = child(self.path, """
import numpy as np
from vibeweights.team11bw import Team
active = db.read()
x = np.eye(4, 480)
if Team(active.team).predict(x)[0].argmax(1).tolist() != [2,3,4,0]:
    raise AssertionError('not the approved revision')
restored = db.revert('A', 2, active.token)
sys.stdout.buffer.write(restored.team)
""")
        self.assertEqual(run.returncode, 0, run.stderr)
        control = self.bx.Journal.create(self.path.with_name('control.db'), founder(),
                                         core=b'fixed', profile=b'local')
        for name, digit, feature in [('A', 1, 0), ('C', 3, 1), ('B', 4, 2)]:
            control.enroll(name, *packet(digit, feature), 'own', control.read().token)
        restored = self.db.read()
        self.assertEqual(restored.team, run.stdout)
        self.assertEqual(restored.team, control.read().team)
        self.assertEqual(restored.members[0][1], 3)
        self.assertEqual(self.db.markers(), (b'fixed', b'local'))
        for invalid in (self.offer, replace(self.offer, parent=restored.token)):
            with self.assertRaises(ValueError):
                self.apply(invalid)
        with self.assertRaises(ValueError):
            self.db.revert('A', 2, later.token)

    def test_team_veto_and_reserve_are_authoritative(self):
        # The unguarded candidate would pass. Its own veto routes back to C.
        self.audio[:, 1] = .75
        blocked = self.c.offer('A', *packet(2, 0, threshold=1.), 'blocked')
        same, result = self.apply(blocked)
        self.assertEqual((same, result['new'], result['accept']), (self.c, 0, False))
        self.reserve[0, 0] = 2.
        same, result = self.apply()
        self.assertEqual((same, result['changes'], result['accept']), (self.c, 1, False))
        self.reserve[0, 0] = .25
        self.assertTrue(self.apply()[1]['accept'])

    def test_invalid_envelopes(self):
        wrong, veto = packet(2, 0, marker=1)
        for kwargs in (dict(revision=True), dict(incumbent='bad'), dict(source='local-revert'),
                       dict(dependencies=('C',)), dict(capsule=wrong, detector=veto),
                       dict(capsule=self.offer.capsule[:-1]), dict(detector=self.offer.detector[:-1]),
                       dict(detector=packet(1, 0)[1]), dict(capsule=packet(3, 1)[0]),
                       dict(capsule=packet(1, 0)[0], detector=packet(1, 0)[1])):
            with self.subTest(fields=list(kwargs)), self.assertRaises(ValueError):
                self.apply(replace(self.offer, **kwargs))
            self.assertEqual(self.db.read(), self.c)

    def test_intervening_writer_invalidates_review(self):
        real = self.bx.assess

        def concurrent(*args):
            result = real(*args)
            self.bx.Journal(self.path).enroll('B', *packet(4, 2), 'later', self.c.token)
            return result

        with patch.object(self.bx, 'assess', concurrent), self.assertRaisesRegex(ValueError, 'changed'):
            self.apply()
        state = self.db.read()
        self.assertEqual(self.c.members[0], state.members[0])
        self.assertEqual([x[0] for x in state.members], ['A', 'B', 'C'])

    def test_process_death_between_writes_and_commit(self):
        proc = child(self.path, """
append = Journal._append
def crash(*args):
    append(*args)
    os._exit(47)
Journal._append = staticmethod(crash)
db.enroll('B', bytes.fromhex('%s'), bytes.fromhex('%s'), 'later', db.read().token)
""" % tuple(b.hex() for b in packet(4, 2)))
        self.assertEqual(proc.returncode, 47, proc.stderr)
        self.assertEqual(self.db.read(), self.c)
        self.assertTrue(self.apply()[1]['accept'])

    def test_independent_journal_and_historical_ownership(self):
        other = self.bx.Journal.create(self.path.with_name('other.db'), founder(),
                                       core=b'fixed', profile=b'local')
        with self.assertRaises(ValueError):
            other.enroll('A', *packet(1, 0), 'first', self.empty.token)
        state, _ = self.apply()
        with self.assertRaises(ValueError):
            self.db.enroll('B', *packet(1, 0), 'first', state.token)
        self.assertEqual(state, self.db.read())

    def test_minimum_evidence_and_margin(self):
        self.votes[29:] = .1
        self.assertFalse(self.apply()[1]['accept'])
        self.votes[:30] = np.eye(10)[[1]*14 + [2]*16]
        self.assertTrue(self.apply()[1]['accept'])

    def test_damaged_predecessor_cannot_be_ignored(self):
        self.apply()
        with sqlite3.connect(self.path) as db:
            db.execute("UPDATE history SET detector=? WHERE id=1", (packet(1, 0, .8)[1],))
        with self.assertRaises(ValueError):
            self.db.read()

    def test_change_only_veto_at_write_is_rolled_back(self):
        real = self.bx.Journal._append

        def changed(db, current, slot, source, capsule, detector):
            return real(db, current, slot, source, capsule, packet(2, 0, threshold=9.)[1])

        with patch.object(self.bx.Journal, '_append', staticmethod(changed)), \
                self.assertRaisesRegex(ValueError, 'candidate changed'):
            self.apply()
        self.assertEqual(self.db.read(), self.c)

    def test_two_writers_one_token(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier
        meet = Barrier(2, timeout=5)

        def enroll(name, n):
            journal = self.bx.Journal(self.path)
            meet.wait()
            try:
                return journal.enroll(name, *packet(n, n), name, self.c.token)
            except ValueError as exc:
                self.assertIn('stale', str(exc))
                return None

        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(enroll, name, n) for name, n in [('B', 4), ('D', 5)]]
            saved = [value for f in futures if (value := f.result(timeout=10)) is not None]
        self.assertEqual(saved, [self.db.read()])

    def test_sole_head_and_invalid_evidence(self):
        journal = self.bx.Journal.create(self.path.with_name('sole.db'), founder(),
                                         core=b'marker', profile=b'other')
        a = journal.enroll('A', *packet(1, 0), 'first', journal.read().token)
        offer = a.offer('A', *packet(2, 0), 'second')
        invalid = self.votes.copy()
        invalid[0, 0] = np.nan
        for x, y, reserve in ((self.audio[:-1], self.votes[:-1], self.reserve),
                              (self.audio, invalid, self.reserve),
                              (self.audio, self.votes, self.reserve[:0])):
            with self.assertRaises(ValueError):
                journal.consider(offer, x, y, reserve)
            self.assertEqual(journal.read(), a)
        audio = np.zeros((100, 480))
        audio[:, 0] = 1
        audio[:, 10] = np.arange(100)
        votes = np.eye(10)[[1]*49+[2]*51]
        active, result = journal.consider(offer, audio, votes, self.reserve)
        self.assertTrue(result['accept'])
        self.assertEqual(active.members[0][1], 2)
        with sqlite3.connect(journal.path) as db:
            db.execute('DELETE FROM history WHERE id=2')
        with self.assertRaisesRegex(ValueError, 'tail'):
            journal.read()

    def test_source_change_after_review_is_not_the_reviewed_offer(self):
        real = self.bx.Journal._append

        def changed(db, current, slot, source, capsule, detector):
            return real(db, current, slot, 'changed', capsule, detector)

        with patch.object(self.bx.Journal, '_append', staticmethod(changed)), \
                self.assertRaisesRegex(ValueError, 'candidate changed'):
            self.apply()
        self.assertEqual(self.db.read(), self.c)
