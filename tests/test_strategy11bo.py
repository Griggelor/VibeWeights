import itertools
import json
from pathlib import Path
import random
import shutil
import subprocess
import sys
import tempfile
import unittest

from vibeweights.bridge11bn import Bridge, canonical
from vibeweights.lesson11bo import Session
from vibeweights.strategy11bo import History, Planner, Rule, allocate
from fit11bo import PARENT, fit
from study11bo import EVIDENCE, inherited


class Strategy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph = json.loads(PARENT.read_bytes())['graphs']['60']
        cls.rule = inherited(EVIDENCE/'rule.json')
        cls.h = History(24, 19, 15, 0)

    def test_exact_budget_optimizer_against_exhaustive_search(self):
        rng = random.Random(7737)
        for n in range(1, 7):
            values = {str(k): (rng.randrange(-5, 6), rng.randrange(-3, 5)) for k in range(n)}
            def score(actions):
                return sum(values[key][q-1] for key, q in actions if q)
            for limit in range(2*n+2):
                result = allocate(values, limit)
                self.assertEqual(len(result), len(dict(result)))
                self.assertLessEqual(sum(dict(result).values()), limit)
                best = max(score(zip(values, choices)) for choices in
                           itertools.product(range(3), repeat=n) if sum(choices) <= limit)
                self.assertEqual(score(result), best)
                self.assertEqual(result, allocate(dict(reversed(list(values.items()))), limit))
        self.assertEqual(allocate({'x': (0, -1)}, 100), ())
        for bad in (-1, True, 2.5):
            with self.assertRaises(ValueError):
                allocate({}, bad)

    def test_cost_of_correlated_agreement(self):
        self.assertEqual(History(5, 4, 3, 0).values(5, 10), (1, 1))
        self.assertEqual(History(5, 4, 4, 1).values(5, 10), (1, 0))
        for bad in ((0, 0, 0, 1), (3, 2, 1, 2), (3, 1, 2, 0), (1, True, 0, 0)):
            with self.assertRaises(ValueError):
                History(*bad)
        p = Planner(self.graph, self.rule)
        self.assertEqual(p.plan(History(0, 0, 0, 0)), ())
        self.assertEqual(p.plan(History(10, 0, 0, 10)), ())
        self.assertEqual(p.plan(self.h, exclude=p.effects), ())

    def test_rule_contains_only_numbers_and_survives_refit(self):
        actual, links = fit()
        self.assertEqual(links, 389)
        self.assertEqual(self.rule, actual)
        raw = actual.encode()
        self.assertEqual(set(json.loads(raw[36:])), {'weights', 'format'})
        self.assertEqual(Rule.load(raw), actual)
        for bad in (raw[:-1], raw + b' ', b'xxx' + raw[3:], raw[:36]+b'{"weights":[]}'):
            with self.assertRaises(ValueError):
                Rule.load(bad)
        with self.assertRaises(ValueError):
            Rule((float('nan'),)*21)

    def test_ledger_and_session_identity(self):
        s = Session(self.graph, self.rule, self.h, 2)
        key = next(iter(s.plan))
        command = dict(op='teach', key=key, source='A', target=None, revision=0)
        s.execute(command)
        old = s.dump()
        with self.assertRaises(ValueError):
            s.execute(command)
        self.assertEqual(s.dump(), old)
        s.execute(dict(op='forget', key=key, source='A', revision=1))
        s.execute(dict(command, revision=2))
        s.execute(dict(op='forget', key=key, source='A', revision=3))
        self.assertEqual(s.spent, 2)
        s = Session.restore(self.graph, self.rule, s.dump())
        with self.assertRaises(ValueError):
            s.execute(dict(command, revision=4))
        for raw in (s.dump()[:-1], old+b' ', b'[]'):
            with self.assertRaises(ValueError):
                Session.restore(self.graph, self.rule, raw)
        with self.assertRaises(ValueError):
            Session.restore(self.graph, Rule((0.,)*21), old)

    def test_production_session_without_numpy_or_training_files(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            module = Path(__file__).resolve().parents[1]/'src/vibeweights'
            for name in ('lesson11bo', 'context11bo', 'strategy11bo', 'sources11bo', 'bridge11bn'):
                shutil.copyfile(module/(name+'.py'), root/(name+'.py'))
            (root/'table').write_bytes(canonical(dict(graphs={'60': self.graph})))
            (root/'rule').write_bytes(self.rule.encode())
            def run(args, commands, ok=True):
                proc = subprocess.run([sys.executable, '-ISB', 'lesson11bo.py', 'table', 'rule',
                                       '--anchors', '60', *args], cwd=root,
                                      input=b''.join((cmd if type(cmd) is bytes else canonical(cmd))+b'\n'
                                                     for cmd in commands),
                                      capture_output=True, timeout=15)
                self.assertEqual(proc.returncode == 0, ok, proc.stderr)
                return [json.loads(row) for row in proc.stdout.splitlines()]
            start = ['--history', '24', '19', '15', '0']
            tasks = run(start, [dict(op='plan')])[0]['tasks']
            self.assertEqual([(t['key'], t['quorum']) for t in tasks],
                             list(Planner(self.graph, self.rule).plan(self.h)))
            key = next(t['key'] for t in tasks if t['quorum'] == 2)
            b = Bridge(self.graph)
            peer = next(iter(b.links[key]))
            old = b.baseline(peer)
            other = next(k for k in b.anchors if k != old)
            read = dict(op='read', key=peer)
            a = dict(op='teach', key=key, source='A', target=other, revision=0)
            first = run(start+['--save', 'a'], [a, read, b'{"op":"plan","op":"plan"}'])
            self.assertEqual(first[0]['state'], 'pending')
            self.assertEqual(first[1]['candidate'], old)
            self.assertIn('error', first[2])
            second = run(['--resume', 'a', '--save', 'b'],
                         [dict(a, source='B', revision=1), read])
            self.assertEqual(second[1]['candidate'], other)
            self.assertEqual(second[1]['sources'], ['A', 'B'])
            last = run(['--resume', 'b'], [read, dict(op='forget', key=key, source='A', revision=2), read])
            self.assertEqual(last[0], second[1])
            self.assertEqual(last[2]['candidate'], old)
            self.assertEqual(last[2]['spent'], 2)
            run(start+['--save', 'b'], [], False)
