"""GT exact alignment, bad sensor returns and held-out cost controls."""
from itertools import permutations, product
from unittest import TestCase

from scripts import alignment11gt as study
from vibeweights.alignment11gt import Frame, infer, questions
from vibeweights.specialists11gh import dot, pin


class AlignmentTest(TestCase):
    def test_signed_matching_and_all_individual_faults(self):
        for signs in product((-1, 1), repeat=3):
            for axes in permutations(range(1, 4)):
                frame = Frame(tuple(s*j for s, j in zip(signs, axes)))
                pairs = tuple((q, frame.forward(q)) for q in questions(3))
                self.assertEqual(infer(pairs), frame)
        mapping = Frame((4, -1, 3, 5, -2, 9, 8, 6, -7))
        pairs = tuple((q, mapping.forward(q)) for q in questions(9))
        self.assertEqual(len(pairs), 6)
        for i, (_, y) in enumerate(pairs):
            for j in range(len(y)):
                damaged = y[:j]+(-y[j],)+y[j+1:]
                self.assertIsNone(infer(pairs[:i]+((pairs[i][0], damaged),)+pairs[i+1:]))
        self.assertIsNone(infer(pairs[:4]))

    def test_ambiguity_repeated_axes_and_wrong_packet(self):
        self.assertIsNone(infer((((2, -2), (-2, 2)),)))
        self.assertIsNone(infer((((2, 2), (2, 2)), ((2, -2), (-2, -2)))))
        for axes in ((1, -1), (2,), (True,), (1, 2.0), ()):
            with self.assertRaises(ValueError):
                Frame(axes)
        frame = Frame((-2, 1))
        own = (-3, 10)
        packet = study.gm.Head.build({'w': frame.forward(own)}).pack()
        raw = frame.receive(packet, pin(packet))
        head = study.gm.Head.restore(raw, pin(raw))
        self.assertEqual(head.weights, (('w', own),))
        for x in product((-1, 1), repeat=2):
            self.assertEqual(dot(frame.forward(own), frame.forward(x)), head.score('w', x))
        with self.assertRaises(ValueError):
            frame.receive(packet, pin(raw))

    def test_actual_debits_and_noise_fallback(self):
        same, moved, bad, fault = study.run([22512])['rows']
        self.assertEqual(same[6][-3:], moved[6][-3:])
        for row in (same, moved, bad):
            self.assertEqual([len(bytes.fromhex(r)) for r in row[4]], [14]*4+[8]*5)
            self.assertTrue(row[3][-1])
            self.assertGreater(row[5][-1], 0)
            self.assertEqual(row[6][-2], row[6][13])
        self.assertEqual(fault[3], [False, False])
        self.assertEqual(fault[5][4:], [0]*5)
        self.assertEqual(len(set(fault[4][4:])), 1)
        self.assertTrue(all(i < 4 for i in bytes.fromhex(fault[4][-1])))
