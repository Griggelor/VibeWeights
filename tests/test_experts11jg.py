"""Small deterministic tests. No downloads or handwriting data required."""
from hashlib import sha256
from pathlib import Path
import runpy
import unittest

import numpy as np

import experts11jg as runner
from vibeweights import experts11jg as lab, portable11jg as wire


class Choice(unittest.TestCase):
    def test_paid_errors_not_diagonal_or_images(self):
        base = np.eye(10, dtype=int)
        p, c = lab.observe((base, np.arange(10)), (base[[3, 5, 5]], np.array([4, 4, 4])))
        self.assertEqual(p.tolist(), [3, 5, 5])
        self.assertEqual(c[4, 5], 2)
        c[7, 4], c[4, 4] = 4, 999
        tasks = lab.requests(c)
        self.assertEqual(tasks['learn3'][4], (4, (1 << 7)+(1 << 5)))
        self.assertEqual(tasks['learn2'][4], (4, 1 << 7))
        self.assertEqual(tasks['fixed2'][4], (4, 1 << 5))
        self.assertEqual(tasks['learn3'][0], (0, 6))

    def test_faulty_school(self):
        with self.assertRaises(ValueError):
            lab.local(np.eye(10, dtype=int), np.zeros(10, dtype=int))
        with self.assertRaises(ValueError):
            lab.local(np.ones((10, 4), dtype=int), np.arange(10))
        with self.assertRaises(ValueError):
            lab.requests(-np.eye(10, dtype=int))

    def test_full_request_budget(self):
        example = np.repeat(np.eye(10, dtype=int), 24, axis=0).reshape(10, 24, -1)
        for arm, tasks in lab.requests(np.zeros((10, 10), dtype=int)).items():
            query = wire.encode(b'JG1Q', 10, tasks)
            answer = lab.teach(query, example)
            n = 45 if arm == 'all45' else 10
            self.assertEqual(len(query), 40+3*n)
            self.assertEqual(len(answer), 40+47*n)
            with self.assertRaises(ValueError):
                lab.teach(query, example[:, :-1])

    def test_duplicates_cannot_cross_the_split(self):
        x = np.arange(830)[:, None]
        labels = np.repeat(np.arange(10), 83)
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            runner.split(27800, x, labels, 0, x[:1])


class Transfer(unittest.TestCase):
    def setUp(self):
        self.tasks = ((0, 2),)
        self.own = np.zeros((10, 2), dtype=int)
        self.query = wire.encode(b'JG1Q', 1, self.tasks)
        self.a = wire.encode(b'JG1A', 1, self.tasks, np.array([[0, -2]]))
        self.b = wire.encode(b'JG1A', 1, self.tasks, np.array([[0, 3]]))

    def test_copy_can_reverse_the_vote(self):
        receiver = lab.Receiver(self.query, (self.a, self.b, self.a))
        packet, count = receiver.fuse(self.own)
        biased = receiver.fuse(self.own, deduplicate=False)[0]
        self.assertEqual(count, 2)
        route = runner.isolated([packet, biased], np.array([[9]]))
        self.assertEqual(route.tolist(), [[[0, 1, 1, 0, 0]], [[0, 1, 1, 1, 1]]])

    def test_after_learning_one_and_all_copies(self):
        receiver = lab.Receiver(self.query, (self.a, self.b, self.a))
        old = receiver.fuse(self.own)
        self.own[1, 1] = 1
        updated = receiver.fuse(self.own)
        self.assertNotEqual(updated, old)
        self.assertEqual(receiver.without(0).fuse(self.own), updated)
        self.assertEqual(receiver.without(0, copies=True).fuse(self.own),
                         lab.Receiver(self.query, (self.b,)).fuse(self.own))
        empty = receiver.without(0, copies=True).without(0).fuse(self.own)
        self.assertEqual(empty, (wire.encode(b'JG1D', 1, (), self.own), 0))
        for bad in (-1, 3, True):
            with self.assertRaises(ValueError):
                receiver.without(bad)

    def test_partial_overlap_not_whole_packet_deduplication(self):
        tasks = ((0, 2), (1, 1))
        q = wire.encode(b'JG1Q', 1, tasks)
        offers = tuple(wire.encode(b'JG1A', 1, tasks, np.array([[5, 6], [7, k]])) for k in (3, 4))
        packet, distinct = lab.Receiver(q, offers).fuse(self.own)
        self.assertEqual(distinct, 3)
        self.assertEqual(wire.decode(packet, b'JG1D')[2][-2:].tolist(), [[5, 6], [14, 7]])

    def test_malformed_and_misaddressed(self):
        other = wire.encode(b'JG1A', 1, ((0, 4),), np.zeros((1, 2), dtype=int))
        body = self.a[:-33]
        truncated = body + sha256(body).digest()
        for bad in (other, self.a[:-1], truncated, self.query):
            with self.assertRaises(ValueError):
                lab.Receiver(self.query, (bad,))
        for tasks in (((0, 1),), ((-1, 2),), ((8, 1024),), ((True, 1),), self.tasks*2):
            with self.assertRaises(ValueError):
                wire.encode(b'JG1Q', 1, tasks)
        with self.assertRaises(ValueError):
            lab.Receiver(self.query, (self.a,)*4)

    def test_range_before_integer_conversion(self):
        too_large = wire.encode(b'JG1A', 1, self.tasks, np.array([[2**31-1, 0]]))
        with self.assertRaisesRegex(ValueError, 'weight bank'):
            lab.Receiver(self.query, (too_large, too_large)).fuse(self.own, deduplicate=False)
        packet = wire.encode(b'JG1D', 1, (), self.own)
        for images in (np.array([[256]]), np.array([[-1]]), np.array([[1.1]]), np.array([[1, 2]])):
            with self.assertRaises(ValueError):
                wire.apply(packet, images)

    def test_abstention_tie_and_reversal(self):
        rows = np.vstack([self.own, [0, -1], [1, -2]])
        rows[9] = [1, -5]
        packet = wire.encode(b'JG1D', 1, ((0, 2), (1, 1)), rows)
        route = wire.apply(packet, np.array([[1], [3], [8]]))
        self.assertEqual(route.tolist(), [[0, 1, 2, 1, 0], [0, 1, 2, 2, 1], [9, 0, 0, 0, 9]])
        m = runner.metrics(np.array([1, 1, 7]), route, np.zeros((10, 10), int))
        self.assertEqual([m[k] for k in ('tied', 'gain', 'outside', 'failed')], [1, 1, 1, 1])

    def test_reconstruction_rejects_altered_evidence(self):
        verifier = Path(__file__).resolve().parents[1]/'docs/evidence/pt11/judge11jc/verify_jg.py'
        v = runpy.run_path(str(verifier))
        x = np.array([[2]])
        record = v['record'](self.own, [(0, [1])], np.array([[0, -3]]), x,
                             np.array([1]), np.zeros((10, 10), dtype=int))
        self.assertEqual(record['gain'], 1)
        for key, wrong in [('gain', 0), ('hit', True), ('trace', '0'*64), ('head', '1'*64)]:
            with self.assertRaisesRegex(ValueError, key):
                v['compare']({**record, key: wrong}, record, 'mutation')
