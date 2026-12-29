"""Frame recovery, actual transfer, variable roles and renewed contracts."""
from itertools import combinations
from unittest import TestCase

from vibeweights import frames11ha as frames
from vibeweights.alignment11gt import Frame
from vibeweights.fused11gm import Head, pin
from vibeweights.probe11gp import Move, Workshop
from vibeweights.specialists11gh import Expert


class MeasurementTest(TestCase):
    def test_driver_inverts_private_frames_and_charges_each_probe(self):
        for axes in ((1, -3, 2), (-2, -1, 3)):
            seen = []
            frame = Frame(axes)

            def sensor(q):
                seen.append(q)
                return frame.forward(q)
            reading = frames.measure(3, sensor)
            self.assertEqual(len(seen), 4)
            self.assertEqual(reading.axes, axes)
            raw = Head.build({'word': frame.forward((3, -2, 1))}).pack()
            self.assertEqual(reading.receive(raw, pin(raw)), Head.build({'word': (3, -2, 1)}).pack())

    def test_invalid_packets_holes_collisions_and_unknowns(self):
        for axes in ((-1, 1), (0, 3), (0, True), (), [0]):
            with self.assertRaises(ValueError):
                frames.Coordinates(axes)
        raw = Head.build({'x': (7, -9, 44)}).pack()
        mapping = frames.measure(3, lambda q: (-q[1], 0, q[0]))
        self.assertEqual(mapping.receive(raw, pin(raw)), Head.build({'x': (44, -7, 0)}).pack())
        with self.assertRaises(ValueError):
            mapping.receive(raw, pin(b''))
        with self.assertRaises(ValueError):
            frames.Coordinates((1,)).receive(raw, pin(raw))
        empty = frames.measure(3, lambda q: (0, 0, 0))
        with self.assertRaises(ValueError):
            empty.receive(raw, pin(raw))
        for mode in ('omit', 'repeat', 'adaptive'):
            self.assertEqual(frames.measure(3, lambda q: (q[1], -q[1], q[2]), mode).axes, (0, 0, 3))
        for bad in ((2, True, 2), (2, 0), (1, 2, 3), (2, 2, 2.0)):
            with self.assertRaises(ValueError):
                frames.measure(3, lambda q: bad)

    def test_every_pair_of_holes_and_single_live_fault(self):
        frame = Frame((-2, 5, 9, -1, 3, 4, -7, 6, 8))
        for holes in combinations(range(9), 2):
            expected = tuple(0 if i in holes else j for i, j in enumerate(frame.axes))
            for bad in range(9):
                if bad in holes:
                    continue
                for flip in range(6):
                    def sensor(q):
                        t = len(log)
                        log.append(q)
                        return tuple(0 if i in holes else -v if (t, i) == (flip, bad) else v
                                     for i, v in enumerate(frame.forward(q)))
                    log = []
                    self.assertEqual(frames.measure(9, sensor, 'adaptive').axes, expected)
                    self.assertIn(len(log), (7, 8))
                    log = []
                    self.assertEqual(frames.measure(9, sensor, 'omit').axes,
                                     expected[:bad]+(0,)+expected[bad+1:])
                    self.assertEqual(len(log), 6)
                    log = []
                    self.assertEqual(frames.measure(9, sensor, 'repeat').axes, expected)
                    self.assertEqual(len(log), 12)

    def test_inconsistent_followup_never_confirms_damaged_column(self):
        calls = []

        def sensor(q):
            calls.append(q)
            return (-q[0] if len(calls) == 1 else q[0], q[1] if len(calls) <= 4 else 0, 0)
        self.assertEqual(frames.measure(3, sensor, 'adaptive').axes, (0, 2, 0))
        self.assertEqual(len(calls), 5)


class SelectionTest(TestCase):
    def setUp(self):
        local = Expert.build('mine', 'own', {w: (0,) for w in 'xyz'})
        offers = (('a', 'x'), ('b', 'x'), ('a', 'y'), ('b', 'z'))
        state = Workshop.start('site', local, dict.fromkeys('xyz', 0), offers, 'uniform')
        self.paid = tuple((w, (k,), k) for w in 'xyz' for k in (-1, 1))
        for s, w in offers:
            move = Move('import', w, s)
            packet = Head.build({w: (-1,) if w == 'z' else (1,)}).pack()
            state = state.observe(move, packet, state.approval(move, packet))
        for w, x, y in self.paid:
            move = Move('teach', w)
            state = state.observe(move, (x, y), state.approval(move, (x, y)))
        self.state = state

    def test_many_to_many_with_non_square_market_and_abstention(self):
        keys = frames.supported(self.state, self.paid)
        self.assertEqual(keys, (('a', 'x'), ('a', 'y'), ('b', 'x')))
        self.assertEqual(frames.supported(self.state, ()), ())
        self.assertEqual(frames.supported(self.state, self.paid[::-1]), keys)
        self.assertEqual(frames.view(self.state, keys).costs, self.state.costs)
        for malformed in (self.paid*2, (('x', (1,), True),), (('z', (1, 1), -1),)):
            with self.assertRaises(ValueError):
                frames.supported(self.state, malformed)

    def test_withdrawal_survives_restore_and_cannot_revive_old_roles(self):
        left = frames.withdraw(self.state, 'a')
        right = frames.withdraw(frames.withdraw(self.state, 'a', 'y'), 'a', 'x')
        self.assertEqual(left, right)
        saved = Workshop.restore(left.pack(), pin(left.pack()))
        self.assertEqual(frames.supported(saved, self.paid), (('b', 'x'),))
        self.assertEqual(saved.local, self.state.local)
        self.assertEqual(saved.costs, self.state.costs)
        with self.assertRaises(ValueError):
            frames.view(saved, (('a', 'x'),))
        with self.assertRaises(ValueError):
            frames.withdraw(saved, 'a')


class DriverTest(TestCase):
    def test_complete_branch_matrix_in_isolated_processes(self):
        from scripts import frames11ha as study
        result = study.run([0])
        self.assertEqual(len(result['rows']), 7)
        self.assertEqual(result['cuts'], 20)
        for row in result['rows']:
            _, stage, _, _, _, trace, paths, selections, prior, scores = row
            self.assertEqual(len(scores), 2*len(paths))
            self.assertEqual(len(paths), len(result['arms'][stage]))
            for sensors, rows, lessons, size in paths:
                self.assertEqual(sensors+rows+lessons, 56 if stage in ('hm', 'hq') else 28)
                self.assertEqual(bool(rows), bool(size))
            self.assertEqual(paths[-1][0], sum(n for n, axes in trace))
            self.assertEqual(paths[-4:], [paths[-1]]*4)
            self.assertEqual(paths[:2], [[0, 0, study.BUDGET[stage], 0]]*2)
            if stage == 'he':
                self.assertTrue(all(axes.count(0) == 3 for n, axes in trace))
                self.assertEqual(paths[2], [12, 0, 16, 0])
            if stage == 'hi':
                self.assertIn(paths[-1][0], (13, 14))
                self.assertEqual(paths[2][:3], [12, 8, 8])
                self.assertEqual(paths[3][:3], [18, 8, 2])
            if stage == 'hm':
                # The rigid assignment is a permutation. Free selection is
                # only constrained by one line per activity.
                for mask in selections[:2]:
                    self.assertTrue(all((mask & (15 << j)).bit_count() == 1 for j in range(0, 16, 4)))
                for mask in selections[:4]:
                    self.assertTrue(all((mask & (0x1111 << i)).bit_count() == 1 for i in range(4)))
            if stage == 'hq':
                self.assertEqual(paths[2], [0, 0, 56, 0])
                self.assertEqual(prior[0][2][:3], [24, 16, 16])
                self.assertNotEqual(prior[1], trace)
        self.assertEqual(study.summary(result['rows'][::-1]), result['summary'])

    def test_no_purchase_if_action_is_unfunded(self):
        from scripts import frames11ha as study
        from unittest.mock import patch
        seed = 28991
        data = study.gp.materials(seed)
        market = study.gp.market(seed, 'aligned', data)[0]
        calibration = study.survey(seed, 'aligned', market)
        with patch.object(study, 'purchase', side_effect=AssertionError('purchase before balance check')):
            with self.assertRaises(ValueError):
                study.study(seed, data, 'ha', 19, calibration)

    def test_bad_scope_never_falls_through_to_all(self):
        from scripts import frames11ha as study
        with self.assertRaises(ValueError):
            study.select(None, (), 'selcted')
        with self.assertRaises(ValueError):
            study.trial(28992, 'ha', 'overlap')
