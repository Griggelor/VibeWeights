"""Exhaustive checks independent of the examiner's arithmetic."""
from hashlib import sha256
import unittest

if __package__:
    from . import panel
    from .panel_judge import truth
else:
    import panel
    from panel_judge import truth


def reference(n):
    # Decode as a set of full cups, with independent bit positions.
    full = {c for c, mask in zip("rbgkpw", (32, 16, 8, 4, 2, 1), strict=True) if n & mask}
    single = lambda group: len(full.intersection(group)) == 1
    selected = "p" in full if "k" in full else "b" not in full
    pairs = [single(pair) for pair in ("rg", "bp", "kw")]
    return (
        n % 2 == 1,
        not full.isdisjoint("bk"),
        single("rp"),
        full.intersection("gw") != {"g"},
        len(set("bpw") - full) == 1,
        len(set("rgkw") - full) < 2,
        selected,
        not single("rw") and single("bg"),
        len(set("bgkpw") - full) in (2, 3),
        ("w" in full and single("kp")) or ("w" not in full and not single("rb")),
        len(full.intersection("rbg")) + len(set("kpw") - full) > 3,
        pairs.count(False) <= 1,
    )


class PanelTest(unittest.TestCase):
    def test_reference(self):
        for n in range(64):
            for i, expected in enumerate(reference(n)):
                actual = truth(i, f"{n:06b}")
                self.assertIs(type(actual), int)
                self.assertEqual(actual, expected, (i, n))

    def test_partition(self):
        parts = panel.split()
        self.assertEqual(list(map(len, parts)), [24, 8, 32])
        self.assertEqual(set().union(*parts), {f"{n:06b}" for n in range(64)})
        for part in parts:
            for a, b in zip(part[::2], part[1::2], strict=True):
                self.assertEqual(int(a, 2) ^ int(b, 2), 63)
            for i in range(12):
                self.assertEqual({truth(i, x) for x in part}, {0, 1})

    def test_public_inputs(self):
        self.assertEqual(panel.NAMES, ("red", "blue", "green", "gold", "pink", "white"))
        self.assertEqual(len(set(panel.RULES)), 12)
        rows = panel.questions()
        self.assertEqual([(k, x) for k, x, _ in rows],
                         [(f"w{i}", x) for i in range(12) for x in panel.split()[0]])
        self.assertEqual(len({p for _, _, p in rows}), 288)
        for k, x, prompt in rows:
            data, rule, suffix = prompt.splitlines()[-3:]
            self.assertEqual(rule, panel.RULES[int(k[1:])])
            self.assertEqual(suffix, "Answer:")
            fields = data.removeprefix("Cups: ").removesuffix(".").split(", ")
            self.assertEqual(tuple(f.split()[0] for f in fields), panel.NAMES)
            bits = {"empty": "0", "full": "1"}
            self.assertEqual("".join(bits[f.split()[1]] for f in fields), x)
        digest = sha256("\n".join(p for _, _, p in rows).encode()).hexdigest()
        self.assertEqual(panel.signature(), digest)
        self.assertEqual(digest, "f8f6dbe27308e27d8cb64deaea18aa75e95ea7bdfef73874507e38a0b6b0be5d")

    def test_bad_arguments(self):
        for i in (-1, 12, True, 1.0, "0", None):
            with self.assertRaises(ValueError):
                truth(i, "000000")
        for x in ("", "00000", "0000000", "000002", "11111 ", 0, None, b"000000"):
            with self.assertRaises(ValueError):
                truth(0, x)
