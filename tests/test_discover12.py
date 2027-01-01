import itertools
import json
from pathlib import Path
import random
import subprocess
import sys
import unittest

from vibeweights import discover12 as d


def pairs():
    return [divmod(k, 100) for k in random.Random(129).sample(
        [100*a+b for a in range(10, 100) for b in range(10, 100)], 100)]


class DiscoveryTests(unittest.TestCase):
    def test_noisy_whole_answers_and_extrapolation(self):
        for u, v in ((2, 5), (9, 8)):
            rows = [(str(a), str(b), str(u*a+v*b if i % 4 else 0))
                    for i, (a, b) in enumerate(pairs())]
            model = d.learn(rows)
            self.assertEqual(model['matches'], 75)
            self.assertEqual(model, d.learn(reversed(rows * 2)))
            self.assertEqual(model['program'], [-1, u, v, 1, 10])
            for a, b in ((0, 0), (999, 8), (72, 954326), (10**100 - 1, 10**120)):
                self.assertEqual(d.solve(model, str(a), str(b)), str(u*a+v*b))

    def test_opposite_direction_and_nondecimal_state(self):
        # Independent closed expression for a two-column artificial teacher.
        def teacher(a, b):
            head = (a//10)*7 + (b//10)*4
            tail = (a%10)*7 + (b%10)*4 + 2*(head//13)
            return str(100*(tail//13) + 10*(head%10) + tail%10)
        rows = [(str(a), str(b), teacher(a, b)) for a, b in pairs()]
        model = d.learn(rows)
        self.assertEqual(model['program'], [1, 7, 4, 2, 13])
        self.assertEqual(d.solve(model, '99', '99'), teacher(99, 99))

    def test_pruning_preserves_both_scores(self):
        rows = [(str(a), str(b), str(2*a + 4*b)) for a, b in pairs()[:15]]
        rows += [('0', '9', '0'), ('5', '187', '6'), ('61', '4', '31245')]
        data = [(d._columns(a, b), y) for a, b, y in rows]
        scores = sorted(sum(d._run(p, cols) == y for cols, y in data)
                        for p in itertools.product(*d._DOMAINS))
        result = d.learn(rows)
        self.assertEqual([result['runner_up'], result['matches']], scores[-2:])

    def test_ambiguous_insufficient_conflicting_and_unrelated(self):
        for rows in ([], [('29', '67', '43')]*80,
                     [(str(a), str(a), str(5*a)) for a in range(10, 100)],
                     [(str(a), str(b), str(a*b)) for a, b in pairs()]):
            model = d.learn(rows)
            self.assertIsNone(model['program'])
            self.assertIsNone(d.solve(model, '19', '48'))
        rows = [(str(a), str(b), str(2*a+5*b)) for a, b in pairs()]
        conflicts = [(a, b, '0') for a, b, y in rows]
        blocked = d.learn(rows * 2 + conflicts)
        self.assertEqual(blocked, d.learn(conflicts + rows))
        self.assertEqual(blocked['matches'], 0)

    def test_feedback_ablation_is_a_refit(self):
        rows = [(str(a), str(b), str(2*a+5*b)) for a, b in pairs()]
        self.assertLess(d.learn(rows, feedback=False)['matches'], 100)
        # For this teacher the end state matters, earlier states never feed back.
        independent = [(str(a), str(b), str(10*(2*(a//10)+5*(b//10)) +
                                                (2*a+5*b)%10)) for a, b in pairs()]
        model = d.learn(independent, feedback=False)
        self.assertEqual(model['program'], [-1, 2, 5, 0, 10])
        self.assertEqual(model['matches'], 100)
        with self.assertRaises(ValueError):
            d.learn(rows, feedback='False')

    def test_bad_inputs_or_model(self):
        model = d.learn([(str(a), str(b), str(2*a+5*b)) for a, b in pairs()])
        for bad in ('', '０', '01', '-1', '+8', '1 ', 8, None):
            with self.assertRaises(ValueError):
                d.learn([('31', '61', bad)])
            self.assertIsNone(d.solve(model, bad, '2'))
        for bad in (None, {}, dict(model, program=[1, 2, 5, True, 10]),
                    dict(model, program=[1, 2, 5, 1, 0]), dict(model, examples=1),
                    dict(model, runner_up=99)):
            self.assertIsNone(d.solve(bad, '31', '42'))

    def test_isolated_json_restart_and_long_signal(self):
        model = d.learn([(str(a), str(b), str(2*a+5*b)) for a, b in pairs()])
        code = """
import json, sys
sys.path.insert(0, sys.argv[1])
from vibeweights.discover12 import solve
print(solve(json.load(sys.stdin), '9'*5000, '1'))
"""
        result = subprocess.run(
            [sys.executable, '-I', '-S', '-B', '-c', code,
             str(Path(d.__file__).resolve().parents[1])],
            input=json.dumps(model), text=True, capture_output=True,
            check=True, timeout=10)
        self.assertEqual(result.stdout.strip(), '2' + '0'*4999 + '3')


if __name__ == '__main__':
    unittest.main()
