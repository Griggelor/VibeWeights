from dataclasses import replace
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from vibeweights.capsule11bo import export_head
from vibeweights.expert11bn import Specialist
from vibeweights.population11bn import Population
from vibeweights.sensor11bm import Sensor
from vibeweights.upgrade11bp import Journal, preview


def root(marker=0):
    arrays = [np.zeros(shape, np.float32) for shape in ((480, 80), 80, (80, 10), 10)]
    arrays[-1][0] = marker
    return Population(Sensor(tuple(arrays))).encode()


def capsule(digit, feature, *, marker=0):
    group = Population.decode(root(marker))
    weights = (*group.base.weights[:3], np.eye(10, dtype=np.float32)[digit])
    gate = np.zeros(481, dtype=np.float32)
    gate[feature] = 1
    key = group.add(Specialist(group.base, Sensor(weights), gate))
    return export_head(group, key)


class Upgrade(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db = Journal.create(Path(tmp.name)/'line.db', root(), core=b'fixed', profile=b'mine')
        self.old = self.db.enroll('A', capsule(1, 0), 'first', self.db.read().token)
        self.offer = self.old.offer('A', capsule(2, 0), 'next')
        self.audio = np.zeros((100, 480))
        self.audio[:, 0] = 1
        self.votes = np.eye(10)[[1]*40+[2]*60]
        self.reserve = np.zeros((1, 480))

    def apply(self, offer=None):
        return self.db.consider(offer or self.offer, self.audio, self.votes, self.reserve)

    def test_selective_after_learning_and_aba(self):
        active, result = self.apply()
        self.assertEqual((0, 40, 60), (result['absent'], result['old'], result['new']))
        self.assertTrue(result['accept'])
        with self.assertRaises(ValueError):
            self.apply()
        with self.assertRaises(ValueError):
            self.db.enroll('A', capsule(3, 1), 'B', active.token)
        later = self.db.enroll('B', capsule(3, 1), 'B', active.token)
        db = Journal(self.db.path)
        with self.assertRaises(ValueError):
            db.revert('A', 2, active.token)
        restored = db.revert('A', 2, later.token)
        observed = Population.decode(restored.model).predict(np.eye(3, 480))[0].argmax(1)
        self.assertEqual([1, 3, 0], observed.tolist())
        self.assertEqual(3, restored.members[0][1])
        self.assertEqual((b'fixed', b'mine'), db.markers())
        with self.assertRaises(ValueError):
            self.apply(replace(self.offer, parent=restored.token))
        self.assertEqual(restored, db.read())

    def test_reject_bad_offer_before_activation(self):
        for change in (dict(revision=True), dict(slot='B'), dict(incumbent='wrong'),
                       dict(dependencies=('A',)), dict(capsule=capsule(2, 0, marker=1)),
                       dict(capsule=capsule(1, 0)), dict(capsule=self.offer.capsule[:-1]),
                       dict(capsule=self.offer.capsule[:38]+b'X'+self.offer.capsule[39:])):
            with self.subTest(change=list(change)), self.assertRaises(ValueError):
                self.apply(replace(self.offer, **change))
            self.assertEqual(self.old, self.db.read())

    def test_real_gate_veto_and_no_gain(self):
        self.assertFalse(self.apply(replace(self.offer, capsule=capsule(4, 0)))[1]['accept'])
        self.reserve[0, 0] = 1
        self.assertEqual(1, self.apply()[1]['changes'])
        self.assertEqual(self.old, self.db.read())
        self.votes[0, 0] = np.nan
        with self.assertRaises(ValueError):
            self.apply()

    def test_review_race(self):
        from vibeweights import upgrade11bp as mod
        real = mod.assess
        def intervening(*args):
            self.db.enroll('B', capsule(3, 1), 'B', self.old.token)
            return real(*args)
        with patch.object(mod, 'assess', intervening), self.assertRaisesRegex(ValueError, 'changed'):
            self.apply()
        self.assertEqual(self.old.members[0], self.db.read().members[0])
        self.assertEqual('B', self.db.read().members[1][0])

    def test_interrupt_after_insert(self):
        real = Journal._append
        def abort(*args):
            real(*args)
            raise InterruptedError
        with patch.object(Journal, '_append', side_effect=abort), self.assertRaises(InterruptedError):
            self.apply()
        self.assertEqual(self.old, Journal(self.db.path).read())
        self.assertTrue(self.apply()[1]['accept'])

    def test_record_corruption_and_preview_isolation(self):
        trial, _ = preview(self.old, self.offer)
        self.assertNotEqual(trial.encode(), self.old.model)
        self.assertEqual(self.old, self.db.read())
        with sqlite3.connect(self.db.path) as con:
            con.execute("UPDATE history SET source='other'")
        with self.assertRaisesRegex(ValueError, 'chain'):
            self.db.read()

    def test_predecessor_cannot_be_claimed_by_another_slot(self):
        active, _ = self.apply()
        with self.assertRaisesRegex(ValueError, 'ownership'):
            self.db.enroll('B', capsule(1, 0), 'another', active.token)
        self.assertEqual(self.old.model, self.db.revert('A', 2, active.token).model)

    def test_detect_history_suffix_loss(self):
        self.apply()
        with sqlite3.connect(self.db.path) as con:
            con.execute('DELETE FROM history WHERE id=2')
        with self.assertRaisesRegex(ValueError, 'tail'):
            self.apply()

    def test_ordinary_sources_cannot_claim_reversal(self):
        with self.assertRaises(ValueError):
            self.apply(replace(self.offer, source='local-revert'))

    def test_process_death_before_commit(self):
        import subprocess
        import sys
        # The child exits inside the real transaction after both writes.
        proc = subprocess.run([sys.executable, '-c', """
from pathlib import Path
import os, sys
from vibeweights.upgrade11bp import Journal
db = Journal(sys.argv[1])
real = Journal._append
def crash(*args):
    real(*args)
    os._exit(47)
Journal._append = staticmethod(crash)
db.enroll("C", bytes.fromhex(sys.argv[2]), "peer", db.read().token)
""", str(self.db.path), capsule(3, 1).hex()], timeout=15, capture_output=True)
        self.assertEqual(47, proc.returncode, proc.stderr)
        self.assertEqual(self.old, Journal(self.db.path).read())
        self.assertTrue(self.apply()[1]['accept'])

    def test_protection_and_benefit_boundaries(self):
        # A single confident example above the old score is insufficient.
        self.votes = np.eye(10)[[1]*49+[2]*50+[3]]
        self.assertFalse(self.apply()[1]['accept'])
        self.votes = np.eye(10)[[1]*49+[2]*51]
        self.assertTrue(self.apply()[1]['accept'])
