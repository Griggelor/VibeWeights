"""Small end-to-end trials, transfer faults, accounting and causal separation."""
import unittest
from unittest.mock import patch

import budget11hz as lab
from vibeweights import budget11hz as b
from vibeweights.specialists11gh import Team

WORDS = lab.WORDS


class Budget(unittest.TestCase):
    def setUp(self):
        self.path = lab.scenes(31111)
        self.scene = next(self.path)
        self.ledger = self.scene[0]

    def test_packet_binding(self):
        # Even rejected offers must have the right position, origin and payload.
        carrier = b.PACKET
        for field in (0, 1, 2, 3, 11):
            class Changed:
                size = carrier.size
                unpack = carrier.unpack

                @staticmethod
                def pack(*record):
                    forged = list(record)
                    forged[field] ^= 1
                    return carrier.pack(*forged)
            with self.subTest(field=field), patch.object(b, 'PACKET', Changed()):
                with self.assertRaisesRegex(ValueError, 'packet'):
                    lab.send(self.ledger, ('X',)*4, 4)

    def test_repeated_delivery_rejected(self):
        carrier = b.PACKET
        first = []

        class Repeated:
            size = carrier.size
            unpack = carrier.unpack

            @staticmethod
            def pack(*record):
                first.append(carrier.pack(*record))
                return first[0]

        with patch.object(b, 'PACKET', Repeated()):
            with self.assertRaisesRegex(ValueError, 'packet'):
                lab.send(self.ledger, ('XY',)*4, 8)
        self.assertEqual(len(first), 2)

    def test_reverse_scope_keeps_actual_meaning(self):
        plan = ('XY', 'Y', 'direct', 'YX')
        before = lab.send(self.ledger, plan, 9)
        after = b.forward(self.ledger, WORDS[::-1], plan[::-1], lab.ha.FIT, 675)
        self.assertEqual(before.head, after.head)
        self.assertCountEqual([(3-j, s, m) for j, s, m in before.routes], after.routes)
        self.assertCountEqual([bytes([3-row[0]]) + row[1:] for row in before.packets], after.packets)

    def test_exam_has_no_influence(self):
        stats = {(False, 'YX'): (3, 5), (True, 'Y'): (2, 4)}
        original = lab.trial(31111, 'ik', 8, stats)
        swapped = tuple((w, tuple(-k for k in x)) for w, x in original[2])
        with patch.object(lab, 'exams', return_value=swapped):
            changed = lab.trial(31111, 'ik', 8, stats)
        self.assertEqual(original[:2], changed[:2])
        self.assertNotEqual(original[-1], changed[-1])

    def test_feedback_is_owned(self):
        with self.assertRaisesRegex(ValueError, 'feedback'):
            self.path.send(self.ledger.receiver.batch)

    def test_exact_limits_and_abstention(self):
        plan = ('flat', '-', '-', '-')
        for bad in (-1, 449, True, 450.0):
            with self.assertRaises(ValueError):
                b.forward(self.ledger, WORDS, plan, lab.ha.FIT, bad)
        delivered = b.forward(self.ledger, WORDS, plan, lab.ha.FIT, 450)
        self.assertEqual(sum(map(len, delivered.packets)), 450)
        self.assertEqual([x[:3] for x in delivered.packets],
                         [bytes((0, j, 1 << j)) for j in range(6)])
        self.assertLess(len(delivered.routes), len(delivered.packets))
        local = lab.send(self.ledger, ('-',)*4, 0)
        self.assertEqual(local.head.weights, self.ledger.receiver.local.weights)
        self.assertEqual((local.routes, local.packets), ((), ()))
        self.assertEqual(b.fixed([2, 3, 5, 6], 449, 'flat'), ('-',)*4)

    def test_no_aliases_or_unknown_routes(self):
        for words, plan in ((WORDS, ('XX',)*4), (WORDS, ('AB',)*4),
                            ((WORDS[1], *WORDS[1:]), ('X',)*4), (WORDS, ('XY',)*3)):
            with self.assertRaises(ValueError):
                b.forward(self.ledger, words, plan, lab.ha.FIT, 600)
        with self.assertRaises(ValueError):
            self.ledger.withdraw('AX')
        with self.assertRaises(ValueError):
            self.ledger.withdraw('Y').withdraw('Y')

    def test_hu_equivalence_for_all_full_groups(self):
        for a in b.ACTIONS:
            if a in ('X', 'Y'):
                continue
            mode = {'-': 'local', 'XY': 'partial_XY', 'YX': 'partial_YX'}.get(a, a)
            original = self.ledger.compose(lab.ha.FIT, *mode.split('_'))
            current = lab.send(self.ledger, (a,)*4, 24)
            self.assertEqual(current.head, original.head)
            paths = tuple((WORDS[j], b.SOURCES[s], frozenset(
                v for k, v in enumerate(b.SOURCES) if m & (1 << k))) for j, s, m in current.routes)
            by_activity = tuple(sorted(paths, key=lambda route: route[0]))
            self.assertEqual(by_activity, tuple((w, s, frozenset(p)) for w, s, p in original.routes))

    def test_gains_choose_order_and_priority(self):
        args = ([7, 4], [6, 8], 150)
        stats = {(False, 'YX'): (3, 8), (False, 'XY'): (2, 8)}
        self.assertEqual(b.choose(*args, stats), ('YX', '-'))
        self.assertEqual(b.choose(*args, stats, (('YX', '-'), (-2, 0))), ('XY', '-'))
        self.assertEqual(b.choose([4, 5], *args[1:], stats), ('-', 'YX'))
        self.assertEqual(b.choose(*args, {}), ('-', '-'))
        with self.assertRaises(ValueError):
            b.choose(*args, {(False, 'X'): (3, 1)})
        with self.assertRaises(ValueError):
            b.choose(*args, stats, (('-', '-'), (1, 0)))

    def test_repeated_cut_and_isolation(self):
        plan = ('XY', 'YX', 'X', 'Y')
        before = lab.send(self.ledger, plan, 6)
        steps = list(lab.revoke(31111, self.scene, plan, before))
        self.assertEqual(len(steps), 6)
        active = 63
        for symbol, delivery, _ in steps:
            active ^= 1 << b.SOURCES.index(symbol)
            self.assertTrue(all(not (row[2] & ~active) for row in delivery.packets))
        self.assertEqual(steps[-1][1].head.weights, self.ledger.receiver.local.weights)
        heads = [d.head for _, d, _ in steps]
        tasks = self.scene[6]
        responses, _ = lab.lab.restart([lab.lab.job(heads, tasks)])
        self.assertEqual(responses[0], [list(head.solve(tasks)) for head in heads])

    def test_history_authority_and_once_only(self):
        feedback = self.scene[3]()
        with self.assertRaisesRegex(ValueError, 'budget'):
            self.scene[3]()
        now = next(self.path)[0]
        baseline = Team.build('site', (), self.scene[-2]).learn(
            self.ledger.receiver.batch + feedback + now.receiver.batch)
        self.assertEqual(baseline.local, now.receiver.local)
        self.assertNotEqual(now.roots, self.ledger.roots)
        with self.assertRaisesRegex(ValueError, 'feedback'):
            b.credit(WORDS, baseline.local, feedback[1:] + feedback[-1:],
                     lab.send(now, ('X',)*4, 4).head)

    def test_no_free_labels_or_exam_contamination(self):
        paid, events = [], []
        actual, transfer = lab.gh.paid, lab.send

        def observe(label, *args):
            records = actual(label, *args)
            paid.extend((w, x) for w, x, _ in records)
            events.append((label, len(records)))
            return records

        def purchase(*args):
            events.append(('send', len(paid)))
            return transfer(*args)

        with patch.object(lab.gh, 'paid', observe), patch.object(lab, 'send', purchase):
            row, _, tasks, _ = lab.trial(31111, 'ik', 3, {(False, 'X'): (1, 2)})
        self.assertEqual(len(paid), 14 + (384+48+24)*2 + 8)
        self.assertEqual(len(paid), len(set(paid)))
        self.assertFalse(set(paid).intersection(tasks))
        self.assertFalse(set(paid).intersection(self.scene[6]))
        self.assertFalse(set(tasks).intersection(self.scene[6]))
        index = events.index(('send', 470))
        self.assertEqual(events[index+1], ('hz-31111-0-feedback', 8))
        self.assertEqual(events[index+2][1], 96)
        self.assertTrue(all(e == ('send', 934) for e in events[-16:]))
        self.assertEqual(row[6][13], row[5][0])

    def test_through_all_stages(self):
        for bad in ([29359], [29360, 29360], [False]):
            with self.assertRaises(ValueError):
                lab.run([29296], bad)
        result = lab.run(range(29296, 29300), [29360, 29408, 29456, 29504, 29505])
        self.assertEqual(set(result['summary']), {'hz6', 'ic6', 'ig6', 'ik3', 'ik8'})
        for row in result['rows']:
            full = len(row[6])-1
            self.assertEqual(row[7][full], 1800)
            self.assertTrue(all(value <= row[2]*75 for i, value in enumerate(row[7]) if i != full))
            self.assertEqual(len(row[-1]), len(row[6])+len(row[9]))
        ig = result['rows'][2]
        self.assertEqual(ig[-1][-1], ig[-1][0])
        self.assertEqual(ig[7][-1], 0)


if __name__ == '__main__':
    unittest.main()
