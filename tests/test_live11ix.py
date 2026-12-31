from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import json
from pathlib import Path
import subprocess
import sys
import unittest

from scripts import live11ix as lab
from vibeweights.live11ix import Live
from vibeweights.source11is import Model, Receiver
from vibeweights.specialists11gh import pin, wire

FIRST = (((1, 1), 1),)
SOURCES = (('donor-a', (4, 1)), ('donor-b', (-4, -1)))
# Constant source credit and deliberate reversal of the first design axis.
MODEL = Model((10_000_000,)+(0,)*15, (-1,)+(0,)*143)


def start():
    return Live('unit', FIRST, SOURCES, MODEL)


class Online(unittest.TestCase):
    def setUp(self):
        self.live = start()

    def test_action_is_not_static_panel(self):
        x = (1, 0)
        fixed = Receiver('unit', FIRST, SOURCES).ballot(x)
        t = self.live.issue(x)
        self.assertEqual((t.choice.answer, fixed.chosen.answer), (1, 0))
        self.live.settle(t, True)
        self.assertEqual(self.live.evidence().events, ((x, -1),))

    def test_first_action_governs_future_feedback(self):
        t = self.live.issue((1, 0))
        self.live.remove('donor-a')
        self.assertGreater(self.live.weights()[0], 0)
        self.assertEqual(t.choice.answer, 1)
        self.live.settle(t, False)
        self.assertEqual(self.live.evidence().events, (((1, 0), 1),))

    def test_no_feedback_no_signal(self):
        before = self.live.evidence()
        t = self.live.issue((-1, 1))
        self.assertEqual(self.live.evidence(), before)
        self.live.settle(t, None)
        self.assertEqual(self.live.evidence().events, (((-1, 1), None),))
        with self.assertRaises(ValueError):
            self.live.settle(t, True)

    def test_bad_input_never_reserves(self):
        raw = self.live.pack()
        for bad in ((0, 0), (1,), (1, True), (1, 1), [1, 1]):
            with self.assertRaises(ValueError):
                self.live.issue(bad)
            self.assertEqual(raw, self.live.pack())

    def test_closed_and_pending_reuse(self):
        t = self.live.issue((1, 0))
        with self.assertRaises(ValueError):
            self.live.issue((1, 0))
        self.live.settle(t, None)
        with self.assertRaises(ValueError):
            self.live.issue((1, 0))

    def test_forged_and_foreign(self):
        t = self.live.issue((1, 0))
        other = start().issue((1, 0))
        for bad in (other, replace(t, number=1), replace(t, word='other'),
                    replace(t, choice=replace(t.choice, answer=0))):
            with self.assertRaises(ValueError):
                self.live.settle(bad, True)
        with self.assertRaises(ValueError):
            self.live.settle(t, 1)
        self.assertEqual(self.live.pending(), (t,))

    def test_one_concurrent_settlement(self):
        t = self.live.issue((1, 0))

        def attempt(_):
            try:
                self.live.settle(t, True)
            except ValueError:
                return 0
            return 1

        with ThreadPoolExecutor(4) as pool:
            self.assertEqual(sum(pool.map(attempt, range(16))), 1)
        self.assertEqual(len(self.live.evidence().events), 1)

    def test_unordered_and_unresolved(self):
        x, y = (1, 0), (0, 1)
        a, b = self.live.issue(x), self.live.issue(y)
        self.live.settle(b, False)
        self.assertEqual(self.live.evidence().events, ((y, 1),))
        self.live.remove('donor-a')
        self.live.settle(a, True)
        reference = Receiver('unit', FIRST, SOURCES[1:])
        for pattern, sign in ((x, -1), (y, 1)):
            ballot = reference.issue(pattern)
            reference.settle(ballot, ballot.chosen.answer == int(sign < 0))
        self.assertEqual(self.live.evidence(), reference.evidence())

    def test_erasure_and_continuation(self):
        self.live.remove('donor-b')
        t = self.live.issue((1, 0))
        self.live.remove('donor-a')
        stored = self.live.pack()
        self.assertNotIn(b'donor-', stored)
        with self.assertRaises(ValueError):
            self.live.remove('donor-a')
        self.live.settle(t, False)
        new = self.live.issue((-1, 1))
        self.live.settle(new, True)
        self.assertEqual(self.live.evidence().sources, ())
        self.assertEqual(len(self.live.evidence().events), 2)


class Restart(unittest.TestCase):
    def setUp(self):
        self.agent = start()
        self.ticket = self.agent.issue((1, 0))
        b = self.agent.issue((-1, 1))
        self.agent.settle(b, None)
        self.agent.remove('donor-a')
        self.raw = self.agent.pack()

    def test_roundtrip(self):
        other = Live.restore(self.raw, pin(self.raw))
        self.assertEqual(other.pack(), self.raw)
        for obj in (self.agent, other):
            obj.settle(self.ticket, False)
        self.assertEqual(self.agent.pack(), other.pack())
        self.assertEqual(self.agent.weights(), other.weights())

    def test_stale_and_modified_checkpoint(self):
        self.agent.settle(self.ticket, True)
        with self.assertRaises(ValueError):
            Live.restore(self.raw, pin(self.agent.pack()))
        changed = json.loads(self.raw)
        changed[-1][0][2] ^= 1
        with self.assertRaises(ValueError):
            Live.restore(wire(changed), pin(self.raw))

    def test_structural_faults_even_with_matching_pin(self):
        for fault in ('duplicate', 'token', 'status', 'bit', 'model', 'source', 'zero', 'text'):
            raw = json.loads(self.raw)
            entries = raw[-1]
            if fault == 'duplicate':
                entries[1][1] = entries[0][1]
            elif fault == 'token':
                entries[1][0] = entries[0][0]
            elif fault == 'status':
                entries[0][-1] = 'late'
            elif fault == 'bit':
                entries[0][2] = False
            elif fault == 'model':
                raw[-2].pop()
            elif fault == 'source':
                raw[3].append(raw[3][0])
            elif fault == 'zero':
                entries[0][1] = [0, 0]
            blob = wire(raw)+(b' ' if fault == 'text' else b'')
            with self.assertRaises(ValueError, msg=fault):
                Live.restore(blob, pin(blob))

    def test_fresh_process(self):
        command = """
import sys
sys.path.insert(0,sys.argv[1])
from vibeweights.live11ix import Live
data = Live.restore(sys.stdin.buffer.read(), sys.argv[2])
data.settle(data.pending()[0], True)
sys.stdout.buffer.write(data.pack())
"""
        src = str(Path(__file__).resolve().parents[1]/'src')
        result = subprocess.run([sys.executable, '-B', '-I', '-W', 'error', '-c', command,
                                 src, pin(self.raw)], input=self.raw, capture_output=True,
                                timeout=30, check=True)
        self.agent.settle(self.ticket, True)
        self.assertEqual(result.stdout, self.agent.pack())

    def test_actual_lab_at_old_start(self):
        m = lab.calibration()
        a = lab.trial(26527, lab.CELLS[0], True, False, m)
        b = lab.trial(26527, lab.CELLS[0], True, True, m)
        self.assertEqual(a[-1], b[-1])
        self.assertTrue(all(k == 0 for t in a[0][1] for k, _ in t[-1]))
        self.assertTrue(all(k > 0 for t in b[0][1] for k, _ in t[-1]))
        self.assertTrue(any(t[4].bit_count() < t[1] for t in a[0][1]))
