"""Contract checks for interrupted and resumed correction."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import choice11ed as ed
from vibeweights.replay11ed2 import POLICIES, Repair


class ReplayTests(unittest.TestCase):
    def setUp(self):
        self.data = ed.du.material()
        self.offers = tuple(f.tokens for f, _, _ in self.data)
        self.school = ed.ActionSchool(self.offers)

    def history(self, policy, faulty):
        return ed.teach_run(self.data, self.school, self.offers, 0, policy, faulty)

    def test_one_reply_at_a_time_and_idempotence(self):
        for p in POLICIES:
            with self.subTest(policy=p):
                bad, actual = self.history(p, True)
                clean, _ = self.history(p, False)
                early = list(bad)[6]
                old = bad.copy()
                repair = Repair(self.offers, p, bad, early, actual[early])
                calls = []

                def answer(i):
                    self.assertNotIn(i, old)
                    self.assertNotIn(i, calls)
                    self.assertEqual(i, tuple(clean)[len(repair.path)])
                    calls.append(i)
                    return clean[i]

                head = repair.advance()
                self.assertEqual(head is None, p not in ('random', 'fixed'))
                while head is None:
                    state = repair.path, repair.pending, repair.used
                    self.assertIsNone(repair.advance(0, self.fail))
                    self.assertEqual(state, (repair.path, repair.pending, repair.used))
                    head = repair.advance(1, answer)
                self.assertEqual(calls, [i for i in clean if i not in old])
                self.assertEqual(repair.used, len(calls))
                self.assertEqual(repair.path, tuple(clean))
                self.assertIsNone(repair.pending)
                self.assertEqual(head.pack(), ed.fit(self.data, clean).pack())
                self.assertIs(repair.advance(10, self.fail), head)
                self.assertEqual(bad, old)

    def test_invalid_and_failed_replies_do_not_advance(self):
        bad, actual = self.history('value', True)
        i = list(bad)[6]
        repair = Repair(self.offers, 'value', bad, i, actual[i])
        self.assertIsNone(repair.advance())
        state = repair.path, repair.pending
        for invalid in (None, True, 6, -1):
            with self.assertRaises(ValueError):
                repair.advance(1, lambda _: invalid)
            self.assertEqual((repair.path, repair.pending), state)
        with self.assertRaises(TimeoutError):
            repair.advance(1, lambda _: self._timeout())
        self.assertEqual((repair.path, repair.pending), state)
        self.assertEqual(repair.used, 5)
        clean, _ = self.history('value', False)
        self.assertEqual(repair.advance(11, clean.__getitem__).pack(), ed.fit(self.data, clean).pack())

    @staticmethod
    def _timeout():
        raise TimeoutError

    def test_future_replies_cannot_steer_the_first_choice(self):
        bad, actual = self.history('expected', True)
        i = list(bad)[6]
        clean, _ = self.history('expected', False)
        for k in list(bad)[7:]:
            bad[k] = (bad[k] + 1) % 6
        repair = Repair(self.offers, 'expected', bad, i, actual[i])
        repair.advance()
        self.assertEqual((repair.path + (repair.pending,))[7], tuple(clean)[7])

    def test_reject_bad_inputs_and_copy_history(self):
        clean, _ = self.history('uncertainty', False)
        i = list(clean)[6]
        for p, log, index, reply in [('other', clean, i, 0), ('value', {}, i, 0),
                                     ('value', clean, -1, 0), ('value', clean, i, True),
                                     ('value', {**clean, i: 9}, i, 1)]:
            with self.assertRaises(ValueError):
                Repair(self.offers, p, log, index, reply)
        repair = Repair(self.offers, 'value', clean, i, clean[i])
        reference = ed.fit(self.data, clean).pack()
        clean.clear()
        for bad in (-1, True, .5, 1):
            with self.assertRaises(ValueError):
                repair.advance(bad)
        self.assertEqual(repair.advance().pack(), reference)
