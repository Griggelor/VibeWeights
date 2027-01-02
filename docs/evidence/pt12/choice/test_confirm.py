"""Contract checks for the public inputs and isolated examiner."""
from pathlib import Path
import subprocess
import sys
import unittest

if __package__:
    from . import confirm, confirm_judge
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import confirm
    import confirm_judge


class ConfirmTests(unittest.TestCase):
    def test_partitions(self):
        parts = confirm.split()
        self.assertEqual(list(map(len, parts)), [24, 8, 32])
        self.assertEqual(set.union(*map(set, parts)), {f"{i:06b}" for i in range(64)})
        for part in parts:
            self.assertEqual({x.translate(str.maketrans("01", "10")) for x in part}, set(part))
            for i in range(8):
                self.assertEqual({confirm_judge.truth(i, x) for x in part}, {0, 1})

    def test_all_labels(self):
        # Accepting patterns in owl, crow, duck, hawk, swan, dove order.
        # Equal group sizes use a Cartesian product of fixed-weight words.
        groups = (("000",), ("001", "010", "100"), ("011", "101", "110"), ("111",))
        tied = {b[0]+a[0]+a[1]+b[2]+b[1]+a[2]
                for group in groups for a in group for b in group}
        patterns = (
            ("??1???",),
            ("?0??0?",),
            ("0??0?0", "1??1?1"),
            ("?01?1?", "?10?1?"),
            ("??11??", "???1?1", "1??0??", "???01?"),
            tied,
            ("11????", "??11??", "????11"),
            ("?0??00", "?1??10", "?0?01?", "?1?00?"),
        )
        for i, accepted in enumerate(patterns):
            for n in range(64):
                x = f"{n:06b}"
                expected = any(all(a == "?" or a == b for a, b in zip(mask, x, strict=True))
                               for mask in accepted)
                value = confirm_judge.truth(i, x)
                self.assertIs(type(value), int)
                self.assertEqual(value, int(expected), (i, x))

    def test_invalid_queries(self):
        for i in (-1, 8, True, 2.0, "0"):
            with self.assertRaises(ValueError):
                confirm_judge.truth(i, "000000")
        for x in ("", "00000", "1000001", "000002", 0, None):
            with self.assertRaises(ValueError):
                confirm_judge.truth(0, x)

    def test_capture_contract(self):
        rows = confirm.questions()
        self.assertEqual(len(confirm.RULES), 8)
        self.assertEqual(len(set(p for _, _, p in rows)), 192)
        self.assertEqual([(t, x) for t, x, _ in rows],
                         [(f"w{i}", x) for i in range(8) for x in confirm.split()[0]])
        for t, x, prompt in rows:
            data, rule, suffix = prompt.splitlines()[-3:]
            self.assertEqual(rule, confirm.RULES[int(t[1])])
            self.assertEqual(suffix, "Answer:")
            items = data.removeprefix("Birds: ").removesuffix(".").split(", ")
            self.assertEqual([s.split()[0] for s in items],
                             "owl crow duck hawk swan dove".split())
            self.assertEqual("".join({"perched": "0", "flying": "1"}[s.split()[1]]
                                     for s in items), x)
        self.assertEqual(confirm.signature(),
                         "3debb5a281c5c7f50f55f11fc8c9b3144445e34f16c694beba6b584e600c9c9a")

    def test_without_examiner(self):
        probe = ("import sys; sys.path.insert(0, '.'); sys.modules['confirm_judge'] = None; "
                 "import confirm; print(confirm.signature())")
        result = subprocess.check_output([sys.executable, "-I", "-B", "-S", "-c", probe],
                                         cwd=Path(__file__).resolve().parent, text=True)
        self.assertEqual(result.strip(), confirm.signature())


if __name__ == "__main__":
    unittest.main()
