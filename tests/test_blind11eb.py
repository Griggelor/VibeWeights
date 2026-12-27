"""Corpus-only checks for PT11EB."""

from itertools import permutations
from unittest import TestCase

from scripts.blind11eb import probes


# Repeated property first. The last four contrasts repeat both properties.
PAIRS = (
    ("pier", "tower", "ac", "bc"),
    ("barn", "gate", "ba", "bc"),
    ("pond", "bridge", "ba", "bc"),
    ("mill", "yard", "ca", "ba"),
    ("amber", "violet", "ac", "ab"),
    ("green", "white", "cb", "ab"),
    ("blue", "gold", "ba", "ca"),
    ("pink", "red", "ca", "cb"),
    ("tailor", "cook", "ac", "bc"),
    ("medic", "pilot", "ba", "bc"),
    ("painter", "poet", "cb", "ca"),
    ("diver", "guard", "cb", "ab"),
    ("farmer", "baker", "ba", "ab"),
    ("black", "orange", "bc", "cb"),
    ("deck", "shore", "ca", "ac"),
    ("poet", "pilot", "ac", "ca"),
)


class BlindCorpusTest(TestCase):
    def test_contrasts(self):
        for names in permutations(("Nina", "Omar", "Luca")):
            lookup = dict(zip("abc", names))
            for verb in ("greets", "helps"):
                rows = probes(names[0], verb, *names[1:])
                self.assertIsInstance(rows, tuple)
                self.assertEqual(len(rows), 32)
                self.assertEqual(len({row[0] for row in rows}), 32)
                for i, (first, second, ref, direct) in enumerate(PAIRS):
                    for j, roles in enumerate((ref, direct)):
                        with self.subTest(pair=i, direct=j, names=names, verb=verb):
                            row = rows[2 * i + j]
                            self.assertIsInstance(row, tuple)
                            text, actor, recipient, flag = row
                            self.assertIs(flag, j == 0)
                            self.assertEqual((actor, recipient), tuple(map(lookup.get, roles)))
                            self.assertRegex(text, r"\A[A-Za-z]+(?: [A-Za-z]+)*\Z")
                            words = text.split()
                            self.assertCountEqual([w for w in words if not w.islower()], names)
                            self.assertEqual([w for w in words if w.endswith("s")
                                              and w not in {"is", "as"}], [verb])
                            self.assertFalse({"no", "never", "not", "neither", "nor"} & set(words))
                            self.assertEqual(words.count(first), 2)
                            self.assertEqual(words.count(second), 2 if i >= 12 else 1)
                            if j:
                                self.assertLess(words.index(actor), words.index(verb))
                                self.assertGreater(words.index(recipient), words.index(verb))

    def test_substitution(self):
        baseline = probes("Ada", "sees", "Ben", "Cleo")
        for a, b, c in permutations(("Mira", "Finn", "Leo")):
            rename = dict(Ada=a, Ben=b, Cleo=c, sees="calls")
            expected = tuple(
                (" ".join(rename.get(w, w) for w in text.split()), rename[x], rename[y], flag)
                for text, x, y, flag in baseline
            )
            self.assertEqual(probes(a, "calls", b, c), expected)
