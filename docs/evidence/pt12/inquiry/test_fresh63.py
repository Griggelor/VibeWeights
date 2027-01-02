"""Exhaustive N63 checks independent of the examiner's switch arithmetic."""
from hashlib import sha256
import unittest

if __package__:
    from . import fresh63 as panel
    from .judge63 import truth
else:
    import fresh63 as panel
    from judge63 import truth


def reference(n):
    # Masks in panel order, with red at the high bit.
    left = n >> 4
    right = n & 3
    return (
        any(n & mask == mask for mask in (40, 34, 10)),
        n & 29 == 17,
        n & 37 in (32, 4, 1),
        n & 22 == 22 or (not n & 4 and bool(n & 40)),
        left == right or {left, right} == {1, 2},
        (31 & ~n).bit_count() == 2,
        n in (21, 22, 25, 26, 37, 38, 41, 42),
        (7 & ~n).bit_count() > (7 & ~(n >> 3)).bit_count(),
    )


class FreshTest(unittest.TestCase):
    def test_tables(self):
        for i, support in enumerate(("rgk", "bywg", "rwy", "wbkrg", "rbky",
                                     "bgwky", "rbgwky", "rbgwky")):
            values = [truth(i, f"{n:06b}") for n in range(64)]
            self.assertTrue(all(type(v) is int for v in values))
            self.assertEqual(values, [reference(n)[i] for n in range(64)], i)
            changed = {color for bit, color in enumerate("ykwgbr")
                       if any(values[n] != values[n ^ (1 << bit)] for n in range(64))}
            self.assertEqual(changed, set(support), i)

    def test_split(self):
        parts = panel.split()
        self.assertEqual(list(map(len, parts)), [24, 8, 32])
        self.assertEqual(set().union(*parts), {f"{n:06b}" for n in range(64)})
        for part in parts:
            for a, b in zip(part[::2], part[1::2], strict=True):
                self.assertEqual(int(a, 2) ^ int(b, 2), 63)
            for i in range(8):
                self.assertEqual({truth(i, x) for x in part}, {0, 1})

    def test_questions(self):
        rows = panel.questions()
        self.assertEqual(len(set(panel.RULES)), 8)
        self.assertEqual([(k, x) for k, x, _ in rows],
                         [(f"w{i}", x) for i in range(8) for x in panel.split()[0]])
        self.assertEqual(len({p for _, _, p in rows}), 192)
        for k, x, prompt in rows:
            data, rule, suffix = prompt.splitlines()[-3:]
            self.assertEqual(rule, panel.RULES[int(k[1:])])
            self.assertEqual(suffix, "Answer:")
            fields = data.removeprefix("Switches: ").removesuffix(".").split(", ")
            self.assertEqual([f.split()[0] for f in fields],
                             "red blue green white black yellow".split())
            bits = {"on": "1", "off": "0"}
            self.assertEqual("".join(bits[f.split()[1]] for f in fields), x)
        digest = sha256("\n".join(p for _, _, p in rows).encode()).hexdigest()
        self.assertEqual(panel.signature(), digest)
        self.assertEqual(digest, "6f8858b583821958af11bdca27086b9244ae2b30217bcd098ef39aeea8d1554a")

    def test_invalid(self):
        for i in (-1, 8, True, 1.0, "0", None):
            with self.assertRaises(ValueError):
                truth(i, "000000")
        for x in ("", "00000", "0000000", "000002", "11111 ", 0, None, b"000000"):
            with self.assertRaises(ValueError):
                truth(0, x)
