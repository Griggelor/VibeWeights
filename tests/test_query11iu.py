from dataclasses import replace
from unittest import TestCase

from scripts import query11iu as q, time11iu as timed, check11iu as check
from vibeweights import query11iu as iu
from vibeweights.effort11hy import Learner, Replay

ZERO = (0,)*iu.WIDTH
A = (10_000,)+ZERO[1:]


class Gating(TestCase):
    def setUp(self):
        self.state = Learner('x', (4, 3)).snapshot()
        self.offer = iu.propose(self.state, 12, ((1, 1), (-1, 1), (1, -1)))

    def test_margin_and_first_tie(self):
        self.assertEqual(self.offer.question, (-1, 1))
        self.assertEqual(self.offer.features[-4:], (50, 14, 42, 0))

    def test_bad_candidates(self):
        for pool in ((), ((0, 1),), ((1, True),), ((1, 1), (1, 1)), ((1,),)):
            with self.assertRaises(ValueError):
                iu.propose(self.state, 12, pool)
        with self.assertRaises(ValueError):
            iu.Question(self.state, (1, 1))

    def test_threshold_and_price(self):
        exact = ((1000,)+ZERO[1:], ZERO)
        self.assertEqual(iu.choose((self.offer,), exact), ('wait', None))
        self.assertEqual(iu.choose((self.offer,), exact, 'free')[0], 'ask')
        self.assertEqual(iu.choose((self.offer,), (A, ZERO), 'no_ask')[0], 'wait')
        self.assertEqual(iu.choose((self.offer,), (A, A))[0], 'ask')
        self.assertEqual(iu.choose((self.offer,), (ZERO, A))[0], 'replay')

    def test_order_and_duplicates(self):
        o = iu.propose(replace(self.state, word='a'), 12, ((-1, 1),))
        for pair in ((o, self.offer), (self.offer, o)):
            self.assertIs(iu.choose(pair, (A, ZERO))[1], o)
        with self.assertRaises(ValueError):
            iu.choose((o, o), (A, ZERO))

    def test_complete_job_differences(self):
        x = (100,)+ZERO[1:]
        actual = iu.fit([(x, (4, 5, 2))])
        self.assertEqual([a[0] for a in actual], [2000, -4000])
        self.assertEqual(actual, iu.fit([(x, (6, 7, 4))]))
        for bad in ((), [(x, (0, -1, 3))], [(x, (0, 0, 25))], [(x, (True, 1, 2))]):
            with self.assertRaises(ValueError):
                iu.fit(bad)


class Paid(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.seed, cls.family = 25216, q.lab.FAMILIES[0]
        cls.prep = q.ht.prepare(cls.seed, cls.family)
        cls.beta = q.ht.lab.coefficients()
        cls.pools, cls.follow = q.reserve(cls.seed, cls.prep)
        cls.goal, _, cls.lessons = q.lab.stream(cls.seed, cls.family, 'missing', cls.prep)
        cls.states, _ = q.lab.learn(cls.prep, cls.lessons, cls.beta)
        cls.options = q.offers(cls.states, cls.prep[0][3], cls.pools)
        cls.offer = cls.options[0]
        cls.s, cls.x = cls.offer.state, cls.offer.question

    def test_paid_partition(self):
        self.assertEqual(len(set(self.follow)), 72)
        self.assertFalse(set(self.follow).intersection(self.prep[0][-1]))
        for w in q.W:
            used = set(self.prep[-1][w]) | {x for x, _ in self.prep[2][w]}
            self.assertFalse(used.intersection(self.pools[w]))
            self.assertFalse((used | set(self.pools[w])).intersection(x for k, x in self.follow if k == w))
            self.assertEqual(sum(k == w for k, _ in self.follow), self.prep[0][3][w])

    def test_unavailable_or_late(self):
        def forbidden(*args):
            self.fail('leaked answer')
        row, bill, wait = q.ask(self.s, self.x, forbidden, 'absent')
        self.assertEqual((row, bill[2], wait), (self.s.bank, -1, None))
        calls = []
        row, bill, wait = q.ask(self.s, self.x, lambda *args: calls.append(args) is None, 'late')
        self.assertEqual((row, bill[2], calls), (self.s.bank, -2, []))
        with self.assertRaises(ValueError):
            wait()
        self.assertEqual(len(calls), 1)

    def test_wrong_not_missing(self):
        good = q.ask(self.s, self.x, q.teacher(self.goal))
        bad = q.ask(self.s, self.x, q.teacher(self.goal), 'wrong')
        self.assertEqual(good[1][2]+bad[1][2], 1)
        self.assertNotEqual(good[0], bad[0])

    def test_ownership_once_only(self):
        a, b = [iu.Question(self.s, self.x) for _ in range(2)]
        with self.assertRaises(ValueError):
            a.settle(b.ticket, False)
        with self.assertRaises(ValueError):
            a.settle(a.ticket, 0)
        self.assertEqual(a.settle(a.ticket, None), self.s.bank)
        with self.assertRaises(ValueError):
            a.settle(a.ticket, True)

    def test_replay_substitution(self):
        bill = Replay(replace(self.s), (self.s.bank,)*3, len(self.s.lessons)+1)
        with self.assertRaises(ValueError):
            q.pay_for_replay(self.s, lambda *args: bill)
        with self.assertRaises(ValueError):
            replace(bill, work=bill.work-1)
        with self.assertRaises(ValueError):
            iu.Question(replace(self.s, bank=self.s.projected), self.x)
        with self.assertRaises(ValueError):
            iu.Question(self.s, self.s.lessons[0][0])

    def test_abstention_has_no_side_effect(self):
        def forbidden(*args):
            self.fail('unexpected purchase')
        grants = {'learned': iu.choose(self.options, (ZERO, ZERO))}
        rows, bill, _ = q.execute('learned', self.states, grants, self.pools, forbidden, forbidden)
        self.assertEqual(rows, {s.word: s.bank for s in self.states})
        self.assertEqual(bill, [0, -1, -1, 0])

    def test_clock_expired_during_question(self):
        expired = False

        def respond(*args):
            nonlocal expired
            expired = True
            return False

        model, ns, code, tried, done = timed.measure(
            'learned', self.prep, self.lessons, self.beta, None, (A, ZERO),
            self.pools, respond, lambda: timed.clock.BUDGET_NS*int(expired))
        self.assertEqual((ns, tried, done), (10**8, 1, 0))
        self.assertIn(code, range(1, 5))
        self.assertEqual(dict(model.weights), {s.word: s.bank for s in self.states})

    def test_confirmation_conflict(self):
        calls = []
        def reply(w, t, i):
            calls.append(t)
            return bool(i)
        row, accepted = check.apply(self.offer, True, reply)
        self.assertIs(calls[0], calls[1])
        self.assertEqual((row, accepted), (self.s.bank, -1))

    def test_channel_switch_is_hidden(self):
        a = check.channel(self.seed, self.family, 'abrupt', 'clean')
        b = check.channel(self.seed, self.family, 'abrupt', 'shock')
        self.assertEqual(a[0], b[0])
        for checks in ((True,)*7, (1,)*8):
            with self.assertRaises(ValueError):
                check.select(self.options, self.prep[0][3], (A, ZERO), (0, 0), 1, checks)

    def test_channel_gates_at_exact_cost(self):
        # Nine good pseudo-counts and one bad. 9*1/9 equals the price times ten.
        g = check.select(self.options, self.prep[0][3], (ZERO, ZERO), (1, 0), 9, (True,)*8)
        self.assertIsNone(g['simple'])
        self.assertIsNone(g['learned'])
        self.assertIsNotNone(g['forced'])

    def test_paired_trial_discard_fault(self):
        def no_replay(state, expired):
            self.fail('unexpected replay')
        rows, _, _ = q.execute(
            'absent', self.states, {'learned': ('ask', self.offer)}, self.pools,
            no_replay, lambda *args: self.fail('missing observation was queried'))
        self.assertEqual(rows, {s.word: s.bank for s in self.states})

    def test_continuation_equals_uninterrupted_use(self):
        for option in self.options:
            s = option.state
            student = Learner.from_paid(*s.origin)
            for x, label in self.lessons[s.word]:
                t = student.issue(x)
                student.finish(t, None if label is None else label == t.answer)
            t = student.issue(option.question)
            student.finish(t, q.teacher(self.goal)(s.word, t))
            updated, _, _ = q.ask(s, option.question, q.teacher(self.goal))
            self.assertEqual(updated, student.snapshot().bank)

    def test_one_extra_observation_for_second_report(self):
        one, hit = check.apply(self.offer, False, lambda w, t, i: False)
        two, other = check.apply(self.offer, True, lambda w, t, i: False)
        self.assertEqual((one, hit), (two, other))

    def test_channel_trial_outputs(self):
        row = check.trial(self.seed, self.family, 'missing', self.prep, self.beta,
                          (A, ZERO), (150, -220), 512, self.pools)
        for checks, faults, data in row[-1]:
            learned, base, error, double, busy, simple, forced = data
            self.assertEqual([base[2], error[2], double[2], busy[2], forced[2]], [0, 1, 2, 1, 9])
            self.assertEqual(learned[2], 8+int(learned[0] != -1))
            self.assertEqual(simple[2], 8+int(simple[0] != -1))
            self.assertEqual(double[3], base[3] if faults in (1, 2) else error[3])
        self.assertEqual(row[-1][0][0], row[-1][4][0])

    def test_no_overlap_with_calibration(self):
        partitions = [q.TRAIN, q.TEST, timed.CLOCK, check.TRAIN, check.TEST]
        self.assertEqual(sum(map(len, partitions)), len(set().union(*partitions)))
        with self.assertRaises(ValueError):
            q.run(tests=q.TRAIN)
        with self.assertRaises(ValueError):
            check.run(training=q.TEST)
