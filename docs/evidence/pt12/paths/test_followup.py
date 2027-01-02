"""Independent set-based reference and public input checks."""
import unittest
from hashlib import sha256

if __package__:
    from . import followup
    from .followup_judge import truth
else:
    import followup
    from followup_judge import truth


def expected(n):
    lamps = {name for bit, name in enumerate("mhfcdp") if n & (1 << bit)}
    group = "cdh" if "m" in lamps else "fp"
    statements = [set("dm") <= lamps, lamps.isdisjoint("hf")]
    return (
        n < 32,
        n & 5 == 5,
        set("dh") <= lamps or set("dc") <= lamps,
        lamps.intersection("mpf") in ({"p"}, {"f"}),
        not (set("hm") - lamps and set("pd") - lamps),
        len(lamps.intersection(group)) == 1,
        statements.count(True) == 1,
        any(set(group) <= lamps for group in ("pdc", "dcf", "cfh", "fhm")),
    )


class FollowupTest(unittest.TestCase):
    def test_reference(self):
        for n in range(64):
            for i, answer in enumerate(expected(n)):
                actual = truth(i, f"{n:06b}")
                self.assertIs(type(actual), int)
                self.assertEqual(actual, answer, (i, n))

    def test_split(self):
        parts = followup.split()
        self.assertEqual(list(map(len, parts)), [24, 8, 32])
        self.assertEqual(set().union(*parts), {f"{n:06b}" for n in range(64)})
        for part in parts:
            for a, b in zip(part[::2], part[1::2], strict=True):
                self.assertEqual(int(a, 2) + int(b, 2), 63)
            for i in range(8):
                self.assertEqual({truth(i, x) for x in part}, {0, 1})

    def test_questions(self):
        rows = followup.questions()
        self.assertEqual(len(set(followup.RULES)), 8)
        self.assertEqual([(k, x) for k, x, _ in rows],
                         [(f"w{i}", x) for i in range(8) for x in followup.split()[0]])
        self.assertEqual(len({p for _, _, p in rows}), 192)
        for k, x, prompt in rows:
            data, rule, suffix = prompt.splitlines()[-3:]
            self.assertEqual(rule, followup.RULES[int(k[1:])])
            self.assertEqual(suffix, "Answer:")
            fields = data.removeprefix("Lamps: ").removesuffix(".").split(", ")
            self.assertEqual([f.split()[0] for f in fields], "pier dock cave fort hill mill".split())
            self.assertEqual("".join({"lit": "1", "dark": "0"}[f.split()[1]] for f in fields), x)
        digest = sha256("\n".join(p for _, _, p in rows).encode()).hexdigest()
        self.assertEqual(followup.signature(), digest)
        self.assertEqual(digest, "5fb6c1f35f12ba304497cd365f2e722ab5b23c0bdbfa2441f96b87ff773c30a7")

    def test_invalid(self):
        for i in (-1, 8, True, 1.0, "0", None):
            with self.assertRaises(ValueError):
                truth(i, "000000")
        for x in ("", "00000", "0000000", "000002", "11111 ", 0, None, b"000000"):
            with self.assertRaises(ValueError):
                truth(0, x)
