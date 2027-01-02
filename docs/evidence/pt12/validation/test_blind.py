"""Independent exhaustive checks for the blind series."""
from hashlib import sha256
import unittest

if __package__:
    from . import blind
    from .blind_judge import truth
else:
    import blind
    from blind_judge import truth


def reference(n):
    ripe = {letter for j, letter in enumerate("gfhlpa") if n & (1 << j)}
    unripe = set("aplhfg") - ripe
    bowls = [len(ripe.intersection(group)) for group in ("ap", "lh", "fg")]
    return (
        ripe.intersection("pfa") == {"p"},
        "h" not in unripe or unripe.isdisjoint("lg"),
        ("l" in ripe and len(ripe.intersection("ah")) == 1) or set("lf") <= unripe,
        len(unripe.intersection("plgf")) == 2,
        unripe.isdisjoint("ag") or ripe.isdisjoint("ph"),
        len(ripe.intersection("hf")) != 1 and not ripe.isdisjoint("lp"),
        ("a" in ripe and len(unripe.intersection("ghf")) <= 1)
        or ripe.intersection("apl") == {"p"},
        max(bowls) != bowls[1],
    )


class BlindTest(unittest.TestCase):
    def test_reference(self):
        for n in range(64):
            for i, answer in enumerate(reference(n)):
                actual = truth(i, f"{n:06b}")
                self.assertIs(type(actual), int)
                self.assertEqual(actual, answer, (i, n))

    def test_relevance(self):
        tables = set()
        for i in range(8):
            values = tuple(truth(i, f"{n:06b}") for n in range(64))
            tables.add(values)
            relevant = [j for j in range(6)
                        if any(values[n] != values[n ^ (1 << j)] for n in range(64))]
            self.assertGreaterEqual(len(relevant), 3)
        self.assertEqual(len(tables), 8)

    def test_split(self):
        parts = blind.split()
        self.assertEqual(list(map(len, parts)), [24, 8, 32])
        self.assertEqual(set().union(*parts), {f"{n:06b}" for n in range(64)})
        for part in parts:
            for a, b in zip(part[::2], part[1::2], strict=True):
                self.assertEqual(int(a, 2) ^ int(b, 2), 63)
            for i in range(8):
                self.assertEqual({truth(i, x) for x in part}, {0, 1})

    def test_questions(self):
        rows = blind.questions()
        self.assertEqual(len(set(blind.RULES)), 8)
        self.assertEqual([(k, x) for k, x, _ in rows],
                         [(f"w{i}", x) for i in range(8) for x in blind.split()[0]])
        self.assertEqual(len({p for _, _, p in rows}), 192)
        for k, x, prompt in rows:
            data, rule, suffix = prompt.splitlines()[-3:]
            self.assertEqual(rule, blind.RULES[int(k[1:])])
            self.assertEqual(suffix, "Answer:")
            fields = data.removeprefix("Fruit: ").removesuffix(".").split(", ")
            names = "apple pear plum peach fig grape".split()
            self.assertEqual([f.split()[0] for f in fields], names)
            bits = {"ripe": "1", "unripe": "0"}
            self.assertEqual("".join(bits[f.split()[1]] for f in fields), x)
        digest = sha256("\n".join(p for _, _, p in rows).encode()).hexdigest()
        self.assertEqual(blind.signature(), digest)
        self.assertEqual(digest, "0bda34ea2cb23516630c677685fc15e10bb574b85f0ddaf94516b292ccff280f")

    def test_invalid(self):
        for i in (-1, 8, True, 1.0, "0", None):
            with self.assertRaises(ValueError):
                truth(i, "000000")
        for x in ("", "00000", "0000000", "000002", "11111 ", 0, None, b"000000"):
            with self.assertRaises(ValueError):
                truth(0, x)
