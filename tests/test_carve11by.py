from hashlib import sha256
from unittest import TestCase

import numpy as np

from vibeweights.carve11by import apply, pack, rank
from vibeweights.capsule11bo import import_head
from vibeweights.expert11bn import Specialist
from vibeweights.population11bn import Population
from vibeweights.routing11bt import Router, bind
from vibeweights.sensor11bm import Sensor, assimilate, unpack


def make(base, w, digit=1, margin=1., cutoff=1.):
    pop = Population(base)
    gate = np.zeros(481, np.float32)
    gate[0] = margin
    specialist = Sensor((*base.weights[:2], w, np.eye(10, dtype=np.float32)[digit]))
    pop.add(Specialist(base, specialist, gate))
    record = pop.encode()
    return record, bind('bias', record, np.array([cutoff], '<f4').tobytes())


class Carve(TestCase):
    def setUp(self):
        self.base = unpack(assimilate((np.eye(480, 80), np.zeros(80),
                                      np.zeros((80, 10)), np.zeros(10))))
        self.zero = np.zeros((80, 10), np.float32)
        self.w = np.arange(800, dtype=np.float32).reshape(80, 10) % 15 - 7
        self.old = make(self.base, self.zero)
        self.new = make(self.base, self.w, 2)

    def decode(self, packet):
        capsule, detector = apply(*self.old, packet)
        group, key = import_head(Population(self.base), capsule)
        Router(group.encode(), detector)
        return group._heads[key], (group.encode(), detector)

    def test_exact_transmission_for_integer_grid_and_full(self):
        for quantized, size in ((True, 513), (False, 3309)):
            packet = pack(*self.old, *self.new, int4=quantized)
            self.assertEqual(len(packet), size)
            self.assertEqual(self.decode(packet)[1], self.new)

    def test_partial_and_reconstruction(self):
        ids = np.arange(10)
        packet = pack(*self.old, *self.new, rows=ids[::-1])
        self.assertEqual(packet, pack(*self.old, *self.new, rows=ids))
        self.assertEqual(len(packet), 519)
        member, _ = self.decode(packet)
        np.testing.assert_array_equal(member.expert.weights[2][10:], 0)
        np.testing.assert_array_equal(member.expert.weights[2][:10], self.w[:10])
        self.assertEqual(member.expert.weights[3].argmax(), 2)
        x = np.eye(10, 480)
        x[:, 10:20] = np.eye(10)
        fitted = pack(*self.old, *self.new, rows=ids, reconstruct=x)
        observed = self.decode(fitted)[0].expert.weights[2][:10]
        expected = self.w[:10] + self.w[10:20]
        expected -= expected.mean(axis=1, keepdims=True)
        np.testing.assert_allclose(observed, expected, atol=1e-6)

    def test_centered_activity_and_stable_ties(self):
        w = self.zero.copy()
        w[0] = 100
        w[1, 0] = 2
        w[2, 0] = 1
        new = Sensor((*self.base.weights[:2], w, self.zero[0]))
        x = np.zeros((2, 480))
        x[:, :3] = [3., .1, 1.]
        self.assertEqual(rank(self.base, new, x)[0], 2)
        self.assertEqual(rank(self.base, new, x, mode='activity')[0], 0)
        self.assertEqual(rank(self.base, new, mode='strength')[0], 1)
        np.testing.assert_array_equal(rank(self.base, self.base, x), np.arange(80))

    def test_binding_and_damage(self):
        packet = pack(*self.old, *self.new, rows=np.arange(10))
        for bad in (packet[:-1], packet+b'x', bytes(len(packet)), packet[:45]+b'x'+packet[46:]):
            with self.assertRaises(ValueError):
                apply(*self.old, bad)
        for other in (self.new, make(self.base, self.zero, cutoff=3.)):
            with self.assertRaises(ValueError):
                apply(*other, packet)
        for other in (make(self.base, self.w, margin=2.), make(self.base, self.w, cutoff=2.)):
            with self.assertRaises(ValueError):
                pack(*self.old, *other)
        with self.assertRaises(ValueError):
            apply(self.old[0], self.new[1], packet)

    def test_invalid_payload_even_with_new_checksum(self):
        short = pack(*self.old, *self.new, rows=np.arange(10))
        dense = pack(*self.old, *self.new, int4=True)
        for original, start, data in ((short, 77, b'\x01'), (short, 86, b'\x50'),
                                      (dense, 77, bytes(4)), (dense, 81, b'\xff'),
                                      (short, 37, np.array([np.nan], '<f4').tobytes())):
            body = original[:start] + data + original[start+len(data):-32]
            with self.assertRaises(ValueError):
                apply(*self.old, body+sha256(body).digest())

    def test_partial_transfer_and_actual_admission(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from vibeweights.capsule11bo import export_head
        from vibeweights.journal11bx import Journal

        def original(pair):
            pop = Population.decode(pair[0])
            return export_head(pop, pop.keys[0]), pair[1]

        prior = make(self.base, self.zero, digit=3, margin=-1.)
        proposed = make(self.base, self.zero, digit=2)
        x = np.zeros((60, 480))
        x[:, 0] = 2
        y = np.eye(10)[[1]*20+[2]*40]
        reserve = np.zeros((310, 480))
        for opts in (dict(rows=np.arange(10)), dict(int4=True)):
            with TemporaryDirectory() as tmp:
                db = Journal.create(Path(tmp)/'db', Population(self.base).encode(),
                                    core=b'fixed', profile=b'private')
                a = db.enroll('A', *original(self.old), 'first', db.read().token)
                state = db.enroll('C', *original(prior), 'peer', a.token)
                patch = pack(*self.old, *proposed, **opts)
                candidate = state.offer('A', *apply(*self.old, patch), 'partial')
                reserve[0, 0] = 2
                rejected, reason = db.consider(candidate, x, y, reserve)
                self.assertEqual(reason['changes'], 1)
                self.assertEqual(rejected, state)
                reserve[0, 0] = 0
                taken, decision = db.consider(candidate, x, y, reserve)
                self.assertTrue(decision['accept'])
                self.assertEqual((decision['old'], decision['new']), (20, 40))
                self.assertEqual(db.revert('A', 2, taken.token).team, state.team)

    def test_script_split_and_paired_counts(self):
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
        try:
            from carve11by import checks, score
        finally:
            sys.path.pop(0)
        x = np.broadcast_to(np.arange(3000).reshape(6, 10, 50, 1), (6, 10, 50, 480))
        features, votes = checks(x, 2)
        ids = features[:, 0]
        self.assertEqual(set(ids % 50), set(range(20, 30)) - {20, 23, 26, 29})
        np.testing.assert_array_equal(ids // 50, 20 + votes.argmax(1))
        self.assertEqual(len(set(ids)), 60)
        order = np.array([299, 300, 499, 500, 699, 700])
        before = np.array([1, 0, 1, 1, 1, 0], dtype=bool)
        after = np.array([0, 1, 0, 1, 0, 0], dtype=bool)
        self.assertEqual(score(before, after, order),
                         [[0, 0, 1], [1, 1, 1], [1, 0, 1], [0, 0, 0]])
