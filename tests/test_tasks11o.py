import collections
import re
import unittest

from scripts import tasks11o
from vibeweights.curriculum11n import vocabulary


def parse(text, meanings, alternate=False):
    clauses = text.rstrip('.').split('. ')
    if alternate:
        q = re.fullmatch(r'Mindestens (\d+) Ziel (\w+)', clauses[0])
        goal, target = int(q[1]), q[2]
        state = {}
        for clause in clauses[1:4]:
            m = re.fullmatch(r'(\d+) Stand (\w+)', clause)
            state[m[2]] = int(m[1])
        events = []
        for clause in clauses[4:]:
            m = re.fullmatch(r'Ab (\d+) falls (\w+), um (\d+) (\w+) (\w+)', clause)
            events.append((m[2], int(m[1]), meanings[m[4]], int(m[3]), m[5]))
    else:
        state = {}
        for clause in clauses[:3]:
            m = re.fullmatch(r'Stand (\w+) (\d+)', clause)
            state[m[1]] = int(m[2])
        events = []
        for clause in clauses[3:-1]:
            m = re.fullmatch(r'Falls (\w+) ab (\d+), (\w+) (\w+) um (\d+)', clause)
            events.append((m[1], int(m[2]), meanings[m[3]], int(m[5]), m[4]))
        q = re.fullmatch(r'Ziel (\w+) mindestens (\d+)', clauses[-1])
        target, goal = q[1], int(q[2])
    assert target == events[-1][-1]
    return state, events, goal


class Tasks11OTests(unittest.TestCase):
    def test_curriculum_and_panels(self):
        meanings = vocabulary(1701)
        phases = tasks11o.training(1790, meanings)
        panels = tasks11o.panels(1790, meanings)
        self.assertEqual(phases, tasks11o.training(1790, meanings))
        self.assertEqual(panels, tasks11o.panels(1790, meanings))
        self.assertEqual([len(x) for x in phases], [96] * 4)
        self.assertEqual({k: len(v) for k, v in panels.items()},
                         dict(single=64, chain=64, cycle=64, merge=64,
                              alternate=64, flip=32, stable=32))
        for rows, size, topology in [(p, 96, 'single' if i < 2 else 'chain') for i, p in enumerate(phases)] + [(panels[k], 64, k) for k in ('single', 'chain', 'cycle', 'merge', 'alternate')]:
            self.assertEqual(collections.Counter((a, b) for _, a, b in rows),
                             {(a, b): size // 4 for a in range(2) for b in range(2)})
            for text, a, b in rows:
                state, events, goal = parse(text, meanings, topology == 'alternate')
                self.assertEqual(tasks11o.truth(state, events, goal), (a, b))
                self.assertEqual(len(state), 3)
                self.assertTrue(all(s != t for s, _, _, _, t in events))
                shape = [(e[0], e[4]) for e in events]
                x, y = shape[0]
                z = next(iter(set(state) - {x, y}))
                kind = 'cycle' if topology == 'alternate' else topology
                expected = {'single': [(x, y)], 'chain': [(x, y), (y, z)],
                            'cycle': [(x, y), (y, x), (x, z)],
                            'merge': [(x, y), (x, y), (y, z)]}[kind]
                self.assertEqual(shape, expected)
        for original, alternate in zip(panels['cycle'], panels['alternate']):
            self.assertEqual(parse(original[0], meanings), parse(alternate[0], meanings, True))
            self.assertEqual(original[1:], alternate[1:])
        for kind in ('flip', 'stable'):
            for first, second in panels[kind]:
                s1, e1, g1 = parse(first[0], meanings)
                s2, e2, g2 = parse(second[0], meanings)
                self.assertEqual((s1, g1), (s2, g2))
                self.assertEqual(e1[1:], e2[1:])
                self.assertEqual(e1[0][:2] + e1[0][3:], e2[0][:2] + e2[0][3:])
                self.assertEqual(e1[0][2], -e2[0][2])
                self.assertEqual(first[2], 1)
                self.assertEqual(second[1:], tasks11o.truth(s2, e2, g2))
                self.assertEqual(first[1] != second[1], kind == 'flip')
        # Every training initial number is below every exam initial number,
        # hence renaming registers or verbs cannot produce a duplicate case.
        for phase in phases:
            for text, _, _ in phase:
                self.assertTrue(all(v < 24 for v in parse(text, meanings)[0].values()))
        for kind in ('single', 'chain', 'cycle', 'merge'):
            for text, _, _ in panels[kind]:
                self.assertTrue(all(v >= 24 for v in parse(text, meanings)[0].values()))


if __name__ == '__main__':
    unittest.main()
