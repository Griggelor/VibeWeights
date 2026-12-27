"""Independent annotations for EA2. No model or learned routing code."""

from itertools import permutations
import unittest

from scripts.reverse11ea2 import incidental, probes


NAMES = ('Nina', 'Paul', 'Zoe')
# For each pair, the explicit participant, role that changes (0 = actor),
# and the two independently annotated referents in report order.
CONTRASTS = (
    ('Zoe', 1, ('captain', 'Nina'), ('cook', 'Paul')),
    ('Nina', 0, ('green', 'Zoe'), ('blue', 'Paul')),
    ('Paul', 0, ('dock', 'Nina'), ('gate', 'Zoe')),
    ('Zoe', 1, ('drummer', 'Paul'), ('singer', 'Nina')),
    ('Nina', 1, ('poet', 'Paul'), ('painter', 'Zoe')),
    ('Paul', 0, ('judge', 'Nina'), ('winner', 'Zoe')),
    ('Zoe', 0, ('coat', 'Nina'), ('cape', 'Paul')),
    ('Nina', 1, ('driver', 'Zoe'), ('guide', 'Paul')),
)
SCENES = (
    ('river', 'Nina', 'Paul'),
    ('stone', 'Paul', 'Zoe'),
    ('yellow', 'Zoe', 'Nina'),
    ('town', 'Paul', 'Nina'),
    ('village', 'Nina', 'Zoe'),
    ('metal', 'Zoe', 'Paul'),
    ('pine', 'Zoe', 'Nina'),
    ('park', 'Nina', 'Zoe'),
)


class ReverseEA2Test(unittest.TestCase):
    def normalized(self, make, names, verb):
        a, b, c = names
        rows = make(a, verb, b, c)
        self.assertIsInstance(rows, tuple)
        rename = dict(zip(names, NAMES))
        rename[verb] = 'salutes'
        out = []
        for row in rows:
            self.assertIsInstance(row, tuple)
            text, actor, recipient = row
            self.assertRegex(text, r'^[A-Za-z]+(?: [A-Za-z]+)*\Z')
            words = text.split()
            for word in (*names, verb):
                self.assertEqual(words.count(word), 1)
            lower = set(text.lower().split())
            self.assertTrue(lower.isdisjoint({'first', 'second', 'left', 'right', 'former', 'latter'}))
            self.assertEqual({w for w in lower if w.endswith('s')} - {'is', 'as'}, {verb})
            out.append(([rename.get(w, w) for w in words], rename[actor], rename[recipient]))
        self.assertEqual(len({tuple(w) for w, _, _ in out}), len(rows))
        return out

    def test_one_word_one_role_same_side(self):
        for names in permutations(NAMES):
            for verb in ('salutes', 'interviews'):
                rows = self.normalized(probes, names, verb)
                self.assertEqual(len(rows), 16)
                for i, (direct, slot, x, y) in enumerate(CONTRASTS):
                    pair = rows[2*i:2*i+2]
                    words = zip(pair[0][0], pair[1][0], strict=True)
                    changes = [j for j, (u, w) in enumerate(words) if u != w]
                    self.assertEqual(len(changes), 1)
                    pos, = changes
                    for (tokens, actor, recipient), (property_word, person) in zip(pair, (x, y)):
                        self.assertEqual(tokens[pos], property_word)
                        self.assertEqual(tokens.count(property_word), 2)
                        self.assertEqual(tokens[:pos].count(property_word), 1)
                        # The earlier mention must attach to the annotated person.
                        before = tokens[:tokens.index(property_word)]
                        self.assertEqual([w for w in before if w in NAMES][-1], person)
                        roles = actor, recipient
                        self.assertEqual((roles[slot], roles[1-slot]), (person, direct))
                        pivot = tokens.index('salutes')
                        self.assertEqual(tokens.index(direct) < pivot, pos < pivot)

    def test_repeated_scenery(self):
        for names in permutations(NAMES):
            for verb in ('salutes', 'interviews'):
                rows = self.normalized(incidental, names, verb)
                for (tokens, x, y), (word, a, b) in zip(rows, SCENES, strict=True):
                    self.assertEqual(tokens.count(word), 2)
                    self.assertEqual((x, y), (a, b))
                    pivot = tokens.index('salutes')
                    self.assertGreater(max(abs(tokens.index(n)-pivot) for n in (a, b)), 1)

    def test_requires_distinct_names(self):
        for make in (probes, incidental):
            for a, b, c in (('A', 'A', 'B'), ('A', 'B', 'A'), ('A', 'B', 'B')):
                with self.assertRaises(ValueError):
                    make(a, 'salutes', b, c)
