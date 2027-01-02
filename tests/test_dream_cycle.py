"""Synthetic wake/sleep checks. No study tasks, labels or archives required."""
import json
from random import Random
import unittest

from vibeweights import dream_cycle as dc, dream_search as ds, growth12 as g


WORDS = tuple(f'{i:06b}' for i in range(64))
POOL = tuple(Random(888).sample(WORDS, 32))


def exact(x):
    return int(x.count('1') == 3)


def threshold(x):
    return int(x.count('1') >= 3)


def table(rule):
    return int(''.join(str(rule(x)) for x in reversed(WORDS)), 2)


def teach(session, rule, n):
    for _ in range(n):
        x = session.issue()
        session.reply(x, rule(x))


class SleepTest(unittest.TestCase):
    def test_boundary_and_frozen_nomination(self):
        session = dc.Lesson(POOL, {'old': table(exact)}, 0)
        with self.assertRaises(ValueError):
            session.reply(POOL[0], 0)
        teach(session, exact, 15)
        self.assertIsNone(session.dream)
        x = session.issue()
        with self.assertRaises(ValueError):
            session.issue()
        for bad, y in [(x, True), (x, 2), ('xxxxxx', 0)]:
            with self.assertRaises(ValueError):
                session.reply(bad, y)
            self.assertEqual(len(session.rows), 15)
            self.assertIsNone(session.dream)
        session.reply(x, exact(x))
        night = session.dream
        self.assertEqual(night.steps, ds.TRIALS * sum(map(len, ds.START)))
        self.assertGreater(night.size, len(ds.START))
        for errors, edges, _, mask, _ in night.proposals:
            bits = dict(zip(WORDS, map(int, f'{mask:064b}'[::-1]), strict=True))
            self.assertEqual(errors, sum(bits[k] != y for k,y in session.rows))
            self.assertEqual(edges, sum(bits[u] != bits[v] for u in WORDS for v in WORDS
                if u < v and sum(a != b for a,b in zip(u,v)) == 1))
        teach(session, exact, 7)
        with self.assertRaises(ValueError):
            session.result()
        teach(session, exact, 1)
        self.assertIsNone(session.issue())
        self.assertIs(night, session.dream)
        self.assertEqual(session.result().candidate, night.best[3])
        self.assertEqual(night.questions, tuple(x for x,_ in session.rows[16:20]))
        self.assertEqual(len(set(dict(session.rows)) & set(POOL)), 24)
        # Flip every future response. Neither probes nor nominee may change.
        other = dc.Lesson(POOL, {'old': table(exact)}, 0)
        teach(other, exact, 16)
        teach(other, lambda x: 1 - exact(x), 8)
        self.assertEqual(other.dream, night)
        self.assertEqual(list(dict(other.rows)), list(dict(session.rows)))
        self.assertFalse(other.result().adopted)
        self.assertEqual(other.result().mask, other.result().local)

    def test_gain_and_counterexample(self):
        # Even a strict win on controls need not improve unseen predictions.
        for rule, expected in [(exact, (17,9)), (threshold, (3,7))]:
            with self.subTest(rule=rule.__name__):
                lesson = dc.Lesson(POOL, {'old': table(rule)}, 0)
                teach(lesson, rule, 24)
                r = lesson.result()
                self.assertTrue(r.adopted)
                self.assertEqual(r.sources, ('old',))
                self.assertNotEqual(r.mask, table(rule))
                self.assertEqual(r.mask, r.candidate)
                self.assertLess(r.checks[1], r.checks[0])
                self.assertLessEqual(r.conflicts[1], r.conflicts[0])
                errors = tuple(sum(y != str(rule(x)) for x,y in zip(WORDS, f'{m:064b}'[::-1])
                                   if x not in POOL) for m in (r.local, r.mask))
                self.assertEqual(errors, expected)

    def test_tie_retains_local(self):
        lesson = dc.Lesson(POOL, {'old': table(exact)}, 2)
        teach(lesson, exact, 24)
        r = lesson.result()
        self.assertEqual(r.checks, (0,0))
        self.assertLess(r.conflicts[1], r.conflicts[0])
        self.assertFalse(r.adopted)
        self.assertEqual(r.mask, r.local)


class WorldTest(unittest.TestCase):
    def test_revision_and_resume(self):
        w = dc.World({'old': table(exact)}, seed=0)
        first = w.study('one', POOL, exact)
        self.assertTrue(first.adopted)
        prefix = w.programs
        self.assertNotEqual(prefix, ds.START)
        rows = []
        second = w.study('two', POOL, lambda x: rows.append(x) or threshold(x))
        third = w.study('three', POOL, exact)
        x = rows[0]
        before = w.dump()
        for key, point, value, rev in [
            ('old', x, 1-threshold(x), 2), ('two', x, threshold(x), 2),
            ('two', x, 1-threshold(x), 3), ('two', x, True, 2),
            ('two', next(k for k in POOL if k not in rows), 1, 2),
        ]:
            with self.assertRaises(ValueError):
                w.correct(key, point, value, revision=rev)
            self.assertEqual(w.dump(), before)
        self.assertEqual(w.correct('two', x, 1-threshold(x), revision=2), ('two','three'))
        self.assertEqual(w.concept('one'), first)
        self.assertEqual(w.programs, prefix)
        self.assertNotEqual(w.concept('two').mask, second.local)
        self.assertEqual(w.concept('three').mask, third.local)
        for key in ('two','three'):
            r = w.concept(key)
            self.assertTrue(r.revised)
            self.assertFalse(r.adopted)
            self.assertEqual((r.program,r.sources,r.checks,r.conflicts), ((),)*4)
        raw = w.dump()
        dc._local.cache_clear()
        restored = dc.World.load(raw)
        self.assertEqual(restored.dump(), raw)
        with self.assertRaises(ValueError):
            restored.correct('two', x, threshold(x), revision=2)
        for world in (w, restored):
            world.study('four', POOL, threshold)
            self.assertEqual(world.correct('two', x, threshold(x), revision=3),
                             ('two','three','four'))
            self.assertEqual(world.programs, prefix)
            self.assertEqual(world.concept('two').mask, second.local)
        self.assertEqual(w.dump(), restored.dump())
        self.assertEqual(dc.World.load(restored.dump()).dump(), restored.dump())

    def test_journal_rechecks_derived_state_and_billing(self):
        w = dc.World({}, seed=1)
        w.study('one', POOL, exact)
        raw = w.dump()
        for item in ('order', 'missing', 'derived', 'programs', 'version'):
            data = json.loads(raw)
            body = data['body']
            rows = body['operations'][0][-1]
            if item == 'order':
                rows.reverse()
            elif item == 'missing':
                rows.pop()
            elif item == 'programs':
                body[item].reverse()
            else:
                body[item] = 77
            data['checksum'] = g.digest(body)
            with self.subTest(item=item), self.assertRaises(ValueError):
                dc.World.load(g.encode(data))

    def test_failure_and_reentrant_publication(self):
        w = dc.World({})
        start = w.dump()
        replies = iter([0]*23 + [None])
        with self.assertRaises(ValueError):
            w.study('failed', POOL, lambda x: next(replies))
        self.assertEqual(w.dump(), start)

        def nested(x):
            if 'inner' not in w.memories:
                w.study('inner', POOL, exact)
            return threshold(x)

        with self.assertRaisesRegex(ValueError, 'stale'):
            w.study('outer', POOL, nested)
        self.assertEqual(list(w.memories), ['inner'])
        with self.assertRaises(ValueError):
            w.study('inner', POOL, self.fail)
