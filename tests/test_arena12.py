"""Independent synthetic cases for the private residual learner."""
import json
import unittest

from vibeweights.arena12 import Arena, Gene, Model, candidates, choose, e


JOINT = [((39, 64), 0), ((64, 47), 0), ((40, 48), -5), ((52, 48), -5),
         ((64, 64), -5), ((60, 3), 0), ((2, 60), 0)]
CROSS = [((39, 2), 0), ((3, 47), 0), ((40, 3), 7), ((56, 4), 7),
         ((2, 48), -4), ((3, 64), -6), ((64, 64), -121)]


def teach(arena, rows):
    for (x, y), delta in rows:
        arena.offer((x, y), x*y + delta)


class ArenaTests(unittest.TestCase):
    def setUp(self):
        self.parent = e.seed()[1]
        self.pid = e.digest(self.parent)
        self.course = Arena(self.parent)

    def test_roundtrip_protection_and_bounds(self):
        genes = (Gene('bulk', 0, 33, -2), Gene('flat', 1, 34, 3))
        original = Model(self.pid, 99, genes)
        restored = Model.load(original.dump(), self.parent)
        self.assertEqual(restored, original)
        self.assertEqual(restored.dump(), original.dump())
        for x in range(1, 101):
            for y in range(1, 101):
                delta = -2*(x//33)*y + (3 if y >= 34 else 0)
                if x > 99 or y > 99:
                    delta = 0
                self.assertEqual(restored.predict(self.parent, (x, y)), x*y + delta)

    def test_invalid_states(self):
        for args in [('flat', 0, 32, 1), ('joint', 0, 36, 1, 32),
                     ('joint', 1, 36, 1, 33), ('flat', 0, 34, 1, 45),
                     ('rate', False, 33, 5), ('bulk', 0, 35, 0),
                     ('flat', 1, 33, True), ('other', 0, 36, 1)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                Gene(*args)
        a, b = Gene('flat', 0, 35, 1), Gene('rate', 1, 40, 2)
        for genes in [(a, a), (b, a), (a, b, b), [a], (Gene('flat', 0, 65, 1),),
                      (Gene('joint', 0, 34, 1, 65),), (Gene('joint', 0, 34, 1, 45), b)]:
            with self.subTest(genes=genes), self.assertRaises(ValueError):
                Model(self.pid, 64, genes)

    def test_snapshot_identity_and_integrity(self):
        model = Model(self.pid, 64, (Gene('flat', 0, 35, 7),))
        raw = model.dump()
        other = e.seed()[0]
        with self.assertRaises(ValueError):
            model.predict(other, (44, 3))
        with self.assertRaises(ValueError):
            Model.load(raw, other)
        for key, value in [('arena', True), ('checksum', 'bad'), ('history', [])]:
            with self.assertRaises(ValueError):
                Model.load(e.encode({**json.loads(raw), key: value}), self.parent)
        obj = json.loads(raw)
        obj['data']['genes'][0]['weight'] = -7
        with self.assertRaises(ValueError):
            Model.load(e.encode(obj), self.parent)
        obj['data']['genes'][0]['start'] = 32
        obj['checksum'] = e.digest(obj['data'])
        with self.assertRaises(ValueError):
            Model.load(e.encode(obj), self.parent)

    def test_joint_rule_and_ablation(self):
        self.assertEqual(candidates(JOINT, 64, joint=False), [])
        teach(self.course, JOINT)
        ballots = self.course.propose(64)
        self.assertEqual(len(ballots), 2)
        for i, (token, (x, y), value) in enumerate(reversed(ballots)):
            self.assertEqual(value, x*y - 5*(x >= 40 and y >= 48))
            self.assertIs(self.course.reply(token, True), True if i else None)
        model = Model.load(self.course.model.dump(), self.parent)
        for x in (39, 40, 51, 64, 65):
            for y in (47, 48, 57, 64, 65):
                self.assertEqual(model.predict(self.parent, (x, y)),
                                 x*y - 5*(40 <= x <= 64 and 48 <= y <= 64))

    def test_two_effects_require_both_checks(self):
        self.assertEqual(candidates(CROSS, 64, cross=False), [])
        teach(self.course, CROSS)
        before = self.course.model
        ballots = self.course.propose(64)
        self.assertEqual(len(ballots), 2)
        self.assertEqual({(x >= 40, y >= 48) for _, (x, y), _ in ballots},
                         {(True, False), (False, True)})
        for token, (x, y), value in ballots:
            self.assertIs(self.course.model, before)
            self.assertEqual(value, x*y + 7*(x >= 40) - 2*x*(y >= 48))
            self.course.reply(token, True)
        for x in (38, 40, 63):
            for y in (47, 48, 61):
                self.assertEqual(self.course.model.predict(self.parent, (x, y)),
                                 x*y + 7*(x >= 40) - 2*x*(y >= 48))
        self.assertEqual(self.parent, e.seed()[1])

    def test_distinguishing_evidence_changes_competition(self):
        rows = [((39, 2), 0), ((40, 3), 6), ((56, 3), 6), ((64, 3), 6)]
        flat = (Gene('flat', 0, 40, 6),)
        rate = (Gene('rate', 0, 40, 2),)
        self.assertIn(flat, candidates(rows, 64))
        self.assertIn(rate, candidates(rows, 64))
        for value, best in [(8, rate), (6, flat)]:
            data = rows + [((60, 4), value)]
            ranked = candidates(data, 64)
            self.assertEqual(ranked[0], best)
            self.assertEqual(candidates(data[::-1], 64), ranked)
        self.assertEqual(candidates(rows[:2], 64), [])
        self.assertEqual(candidates(rows + [((52, 4), 0), ((48, 5), 0)], 64), [])

    def test_veto_and_missing_votes_preserve_active_model(self):
        teach(self.course, CROSS)
        for token, _, _ in self.course.propose(64):
            self.course.reply(token, True)
        active = self.course.model
        self.assertTrue(active.genes)
        for limit, veto in [(72, False), (80, None)]:
            teach(self.course, [((limit, 2), 7)])
            first, second = self.course.propose(limit)
            self.assertIsNone(self.course.reply(first[0], veto))
            self.assertIs(self.course.reply(second[0], True), False)
            self.assertIs(self.course.model, active)
            self.assertEqual(active.correction((limit, 2)), 0)
            with self.assertRaises(ValueError):
                self.course.propose(limit)

    def test_protocol_rejects_reuse_and_invalid_input(self):
        c = self.course
        for x, y in [((1, 4), 4), ((7, 9), 63), ((True, 4), 4),
                     ((40, 2), False), ((40, 2), 10**36 + 1)]:
            with self.assertRaises(ValueError):
                c.offer(x, y)
        self.assertEqual(c.history, [])
        teach(c, JOINT)
        c.history.clear()
        c.blocked.clear()
        self.assertEqual(c.history, JOINT)
        with self.assertRaises(ValueError):
            c.offer([39, 64], 2496)
        with self.assertRaises(ValueError):
            c.propose(63)
        first, second = c.propose(64)
        self.assertEqual(len(c.blocked), len(JOINT) + 2)
        with self.assertRaises(ValueError):
            c.propose(64)
        with self.assertRaises(ValueError):
            c.offer((44, 4), 176)
        for token, vote in [('unknown', True), (first[0], 1)]:
            with self.assertRaises(ValueError):
                c.reply(token, vote)
        self.assertIsNone(c.reply(first[0], True))
        with self.assertRaises(ValueError):
            c.reply(first[0], True)
        self.assertIs(c.reply(second[0], False), False)
        with self.assertRaises(ValueError):
            c.reply(second[0], True)
        with self.assertRaises(ValueError):
            c.offer(first[1], first[2])

    def test_query_geometry_and_freshness(self):
        for focus in (False, True):
            c = Arena(self.parent)
            for limit in (36, 64, 64, 96, 96, 96):
                for _ in range(4):
                    x, y = choose(limit, c.history, c.blocked, focus=focus)
                    self.assertTrue(2 <= min(x, y) <= max(x, y) <= limit)
                    self.assertTrue(min(x, y) <= 5 or x % 4 == 0 or y % 4 == 0)
                    self.assertNotIn((x, y), c.blocked)
                    c.offer((x, y), x*y)
                for token, (x, y), value in c.propose(limit):
                    self.assertEqual(value, x*y)
                    c.reply(token, True)
            self.assertEqual(len(c.history), 24)
            self.assertEqual(len(c.blocked), 36)
            self.assertEqual(c.model.genes, ())

    def test_require_joint_evidence_before_adding(self):
        # The same two effects could cancel or interact when both apply.
        pair = (Gene('flat', 0, 40, 7), Gene('rate', 1, 48, -2))
        self.assertNotIn(pair, candidates(CROSS[:-1], 64))
        self.assertNotIn(pair, candidates(CROSS[:-1]+[((64,64),0)], 64))
        self.assertIn(pair, candidates(CROSS, 64))

    def test_causal_schedule_and_optional_saving(self):
        from vibeweights.arena12 import Clock
        for sparse in (True, False):
            clock = Clock(sparse=sparse)
            calls = []
            for n in range(1,121):
                if clock.observe((99 if n==21 else 9,7)):
                    calls.append((n,clock.reach))
            self.assertEqual(calls, [(21,99)] if sparse else
                             [(20,32),(21,99),(60,99),(80,99),(100,99),(120,99)])
            with self.assertRaises(ValueError):
                clock.observe((True,12))
            self.assertEqual(clock.count,120)
