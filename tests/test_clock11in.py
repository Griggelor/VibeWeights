"""Deadline boundaries, fixed-route parity, and independence of phase and family."""
from collections import Counter
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

from scripts import clock11in as clock
from vibeweights import effort11hy as e
from vibeweights.anticipate11hx import Router
from vibeweights.transfer11gz import Space

lab = clock.lab
ZERO = ((0,)*20,)*4
EXTRA = ((0,)*20, (1,)+(0,)*19, (0,)*20, (0,)*20)


class Timing(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.router = Router(((1,)*24,)*9)
        cls.beta = lab.ht.lab.coefficients()
        cls.prep = lab.ht.prepare(24929, 'nonuniform')
        cls.lessons = lab.stream(24929, 'nonuniform', 'missing', cls.prep)[2]

    def test_fixed_rows_equal_full_calculation_without_bank(self):
        # Exercise the real projection, both selectors and missing outcomes.
        states, _ = lab.learn(self.prep, self.lessons, self.beta)
        invoice = lab.invoice(self.prep, self.beta, self.router)
        for arm in ('ht', 'hx'):
            full, _ = e.apply(states, self.prep[0][3], ZERO, arm, 4, invoice)
            with patch.object(e.Learner, 'issue', side_effect=AssertionError('unexpected bank')):
                rows, attempts, used = clock.direct(self.prep, self.lessons, self.beta, arm,
                                                    lambda: False, self.router)
            self.assertEqual((rows, attempts, used), (full, 4, 4))

    def test_exact_deadline_discards_completed_row(self):
        base, _, _ = clock.direct(self.prep, self.lessons, self.beta, 'project', lambda: False)
        for stop in (clock.BUDGET_NS, clock.BUDGET_NS+1):
            now = [0]

            def finish(*args):
                now[0] = stop
                return (100,)*9

            with patch.object(clock, 'process_time_ns', side_effect=lambda: now[0]), \
                    patch.object(clock, 'fixed', side_effect=finish) as calls:
                head, cpu, attempts, used = clock.timed('hl', self.prep, self.lessons,
                                                        self.beta, self.router, ZERO, 24929)
            self.assertEqual((cpu, attempts, used, calls.call_count), (stop, 1, 0, 1))
            self.assertEqual(dict(head.weights), base)

    def test_last_contact_expiry_blocks_final_vote(self):
        w = lab.W[0]
        x = self.lessons[w][0][0]
        # Use a valid small space to isolate the exact post-contact boundary.
        small = Space(((1,)*9, (-1,)*9))
        stops = iter((False, True))
        with patch.object(lab.ht.lab, 'SPACE', small), patch.object(lab.ht.hl, 'LARGE', small), \
                patch.object(Router, 'compile', side_effect=AssertionError('late forecast')):
            result = clock.fixed(self.prep[2][w], self.prep[3][w], ((x, 1),),
                                 self.beta, 'hx', self.router, lambda: next(stops))
        self.assertIsNone(result)

    def test_mandatory_contacts_survive_timeout(self):
        checks = []

        def expired():
            checks.append(True)
            return True

        rows, tried, done = clock.direct(self.prep, self.lessons, self.beta, 'ht', expired)
        self.assertEqual((len(checks), tried, done), (40, 0, 0))
        checks.clear()
        states, _ = lab.learn(self.prep, self.lessons, self.beta, expired)
        self.assertEqual(len(checks), 40)
        self.assertEqual(rows, {s.word: s.projected for s in states})

    def test_rotation_balanced_in_both_families(self):
        seen = Counter()
        actual = e.schedule

        def observe(states, demand, coef, policy, limit, turn):
            plan = actual(states, demand, coef, policy, limit, turn)
            pair = tuple(g.word for g in plan if g.route >= 2)
            seen[lab.FAMILIES[seed % 2], pair] += 1
            return plan

        self.assertEqual(clock.CLOCK, range(25996, 26008))
        with patch.object(e, 'schedule', side_effect=observe), patch.object(clock, 'BUDGET_NS', 0):
            for seed in clock.CLOCK:
                _, _, tried, done = clock.timed('periodic', self.prep, self.lessons, self.beta,
                                                self.router, EXTRA, seed)
                self.assertEqual((tried, done), (0, 0))
        words = sorted(lab.W)
        self.assertEqual(seen, {(f, tuple(words[i:i+2])): 3 for f in lab.FAMILIES for i in (0, 2)})

    def test_no_access_to_simulator_targets_or_exam(self):
        # The timed route should need only demand, purchased history and sources.
        public = ((None, None, None, self.prep[0][3]), None,
                  self.prep[2], self.prep[3], None, None)
        with patch.object(clock, 'process_time_ns', return_value=0):
            for arm in ('priority', 'hx'):
                def measure(prepared):
                    return clock.timed(arm, prepared, self.lessons, self.beta, self.router,
                                       EXTRA, 24929)
                self.assertEqual(measure(self.prep), measure(public))

    def test_fit_shape(self):
        def read(coef):
            return clock.coefficients(SimpleNamespace(read_bytes=lambda: clock.wire({'coefficients': coef})))

        self.assertEqual(read(ZERO), ZERO)
        for bad in (ZERO[1:], ((True,)*20,)*4, ((1,)*19,)*4):
            with self.assertRaises(ValueError):
                read(bad)
