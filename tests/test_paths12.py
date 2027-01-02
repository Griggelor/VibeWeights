"""Independent, synthetic checks of the delayed selector and its event log."""
import json
import unittest
from unittest.mock import patch

from vibeweights import growth12 as g
from vibeweights.paths12 import FEATURES, Paths


POINTS = tuple(f'{i * 19 % 64:06b}' for i in range(32))
TEACH, EXTRA = POINTS[:24], POINTS[24:]
SOURCES = tuple(tuple(int(x[i]) for x in TEACH) for i in range(4))
POOL = tuple(int(name == 'pool') for name in FEATURES)
LOCAL = tuple(int(name == 'local') for name in FEATURES)


def learner(streams=SOURCES, params=POOL):
    return Paths(TEACH, EXTRA, streams, params)


def label(x):
    return int(x[4])


def advance(model):
    ticket, point = model.issue()
    model.reply(ticket, label(point))
    return point


class PathsTest(unittest.TestCase):
    def test_credit_for_forecast_before_learning_and_shared_questions(self):
        pool, local = learner(), learner(params=LOCAL)
        credit = [0] * 6
        recent = [0.] * 6
        changed = False
        for step in range(1, 13):
            before = pool.decision()
            ticket, x = pool.issue()
            self.assertEqual(x, advance(local))
            self.assertEqual(before, pool.decision())
            if step > 4:
                for i, head in enumerate(before.heads):
                    hit = int(g.infer(head, x) == label(x))
                    credit[i] += hit
                    recent[i] = (recent[i] + hit) / 2
            pool.reply(ticket, label(x))
            after = pool.decision()
            self.assertEqual(after.count, step)
            self.assertEqual(after.credit, tuple(credit))
            self.assertEqual(after.heads, local.decision().heads)
            self.assertEqual(after.features, local.decision().features)
            self.assertEqual(after.winner, int(step >= 6))
            self.assertEqual(local.decision().winner, 0)
            changed |= after.head != local.decision().head
            for i, head in enumerate(after.heads):
                features = dict(zip(FEATURES, after.features[i], strict=True))
                self.assertAlmostEqual(features['recent'], recent[i])
                self.assertAlmostEqual(features['accuracy'], credit[i] / max(1, step - 4))
                for _, point, y, _ in pool.history:
                    self.assertEqual(g.infer(head, point), y)
        self.assertTrue(changed)
        self.assertGreater(max(credit), min(credit))
        self.assertEqual(len({x for _, x, _, _ in pool.history}), 12)

    def test_one_shot_streams_keep_all_paths(self):
        standard, once = learner(), learner(iter(SOURCES))
        for _ in range(8):
            self.assertEqual(advance(standard), advance(once))
            self.assertEqual(standard.decision(), once.decision())

    def test_anonymous_permutation_affine_contrasts_and_independent_local_path(self):
        a = learner()
        b = learner(tuple(tuple(7 - 3 * y for y in row) for row in reversed(SOURCES)))
        solo = learner(())
        for step in range(1, 9):
            x = advance(a)
            self.assertEqual(x, advance(b))
            if step <= 4:
                self.assertEqual(x, advance(solo))
                self.assertEqual(a.decision().head, solo.decision().head)
            left, right = a.decision(), b.decision()
            self.assertEqual(left.head, right.head)
            for field in ('heads', 'credit', 'features'):
                data = getattr(right, field)
                self.assertEqual(getattr(left, field), data[:2] + data[:1:-1])

    def test_gap_correction_and_restart_without_measurements(self):
        clean, delayed = learner(), learner()
        for _ in range(4):
            self.assertEqual(advance(clean), advance(delayed))
        prefix = clean.decision()
        questions = [delayed.issue() for _ in range(6)]
        for ticket, x in questions:
            other, point = clean.issue()
            self.assertEqual(point, x)
        for ticket, x, _, _ in clean.history[4:]:
            clean.reply(ticket, label(x))
        for ticket, x in reversed(questions[1:]):
            delayed.reply(ticket, label(x))
            self.assertEqual(delayed.decision(), prefix)
        with patch('vibeweights.choice12._support', side_effect=AssertionError):
            raw = delayed.dump()
            resumed = Paths.load(raw, TEACH, EXTRA, POOL)
            self.assertEqual(resumed.history, delayed.history)
            self.assertEqual(resumed.decision(), prefix)
            ticket, x = questions[0]
            resumed.reply(ticket, 1 - label(x))
            self.assertNotEqual(clean.decision(), resumed.decision())
            resumed.reply(ticket, label(x), revision=2)
            self.assertEqual(clean.decision(), resumed.decision())
            restored = Paths.load(resumed.dump(), TEACH, EXTRA, POOL)
            self.assertEqual(restored.history[4], (ticket, x, label(x), 2))
            self.assertEqual(restored.decision(), clean.decision())
            self.assertEqual(advance(restored), advance(clean))
            self.assertEqual(restored.decision(), clean.decision())

    def test_invalid_feedback_is_atomic(self):
        model = learner()
        ticket, _ = model.issue()
        foreign, _ = learner().issue()

        def reject(key, value, revision):
            with self.subTest(key=key, value=value, revision=revision):
                raw, state = model.dump(), model.decision()
                with self.assertRaises(ValueError):
                    model.reply(key, value, revision=revision)
                self.assertEqual(raw, model.dump())
                self.assertEqual(state, model.decision())

        for bad in (None, True, 1., -1, 2, '0'):
            reject(ticket, bad, 1)
        for rev in (None, True, 1., 0, -1, 2):
            reject(ticket, 0, rev)
        reject(foreign, 1, 1)
        reject(None, 1, 1)
        model.reply(ticket, 0)
        for y, rev in ((0, 1), (1, 1), (0, 2), (1, 3)):
            reject(ticket, y, rev)
        model.reply(ticket, 1, revision=2)
        reject(ticket, 0, 2)

    def test_exhaustion_abstention_and_recovery(self):
        model = learner()
        pending = [model.issue() for _ in POINTS]
        self.assertEqual({x for _, x in pending}, set(POINTS))
        self.assertIsNone(model.issue())
        self.assertIsNone(model.decision().head)
        for ticket, x in pending:
            model.reply(ticket, sum(map(int, x)) % 2)
        self.assertEqual(model.decision().count, len(POINTS))
        self.assertIsNone(model.decision().head)
        for ticket, x in pending:
            if sum(map(int, x)) % 2 != label(x):
                model.reply(ticket, label(x), revision=2)
        self.assertIsNotNone(model.decision().head)
        self.assertIsNone(model.issue())

    def test_snapshot_isolation_and_checkpoint_contract(self):
        model = learner()
        advance(model)
        raw = model.dump()
        model.decision().head['weights'].clear()
        self.assertEqual(model.decision(), Paths.load(raw, TEACH, EXTRA, POOL).decision())
        for teach, extra, params in ((TEACH[::-1], EXTRA, POOL), (TEACH, EXTRA, LOCAL),
                                     (TEACH[:-1], TEACH[-1:] + EXTRA, POOL)):
            with self.assertRaises(ValueError):
                Paths.load(raw, teach, extra, params)
        checkpoint = json.loads(raw)
        events = checkpoint['body']['events']
        events[0][1] ^= 1
        with self.assertRaises(ValueError):
            Paths.load(g.encode(checkpoint), TEACH, EXTRA, POOL)
        for bad in (events[0], [1, None, 1], [1, 1, 0], [1, True, 1], [32, 1, 1]):
            checkpoint['body']['events'] = [events[0], bad]
            checkpoint['checksum'] = g.digest(checkpoint['body'])
            with self.assertRaises(ValueError):
                Paths.load(g.encode(checkpoint), TEACH, EXTRA, POOL)

    def test_bad_panels_and_selectors(self):
        for streams in ((SOURCES[0][1:],), ((float('nan'),) * 24,), ((False,) * 24,)):
            with self.assertRaises(ValueError):
                learner(streams)
        for params in (POOL[:-1], POOL + (0,), (float('inf'),) + POOL[1:]):
            with self.assertRaises(ValueError):
                learner(params=params)
        with self.assertRaises(ValueError):
            Paths(TEACH, TEACH[:1], SOURCES, POOL)
