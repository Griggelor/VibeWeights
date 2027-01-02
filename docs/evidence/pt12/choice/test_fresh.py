"""Contract checks for the public inputs and isolated examiner."""
from pathlib import Path
import subprocess
import sys
import unittest

if __package__:
    from . import fresh, fresh_judge
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import fresh
    import fresh_judge


class FreshTests(unittest.TestCase):
    def test_partitions(self):
        parts = fresh.split()
        self.assertEqual(list(map(len, parts)), [24, 8, 32])
        self.assertEqual(set.union(*map(set, parts)), {f"{i:06b}" for i in range(64)})
        for part in parts:
            self.assertEqual({x.translate(str.maketrans("01", "10")) for x in part}, set(part))
            for i in range(8):
                self.assertEqual({fresh_judge.truth(i, x) for x in part}, {0, 1})

    def test_all_labels(self):
        # Manually enumerated accepting patterns on the relevant coordinates.
        patterns = (
            ("4", {"0"}),
            ("05", {"00", "11"}),
            ("23", {"00", "01", "10"}),
            ("14", {"10"}),
            ("035", {"100", "010", "001"}),
            ("215", {"000", "001", "010", "100"}),
            ("3104", {"0000", "0001", "0010", "0011", "1011", "1111"}),
            ("2501", {"0100", "1000", "1100", "1101", "1110"}),
        )
        for i, (indices, accepted) in enumerate(patterns):
            for n in range(64):
                x = f"{n:06b}"
                expected = "".join(x[int(j)] for j in indices) in accepted
                value = fresh_judge.truth(i, x)
                self.assertIs(type(value), int)
                self.assertEqual(value, int(expected), (i, x))

    def test_invalid_queries(self):
        for i in (-1, 8, True, 2.0, "0"):
            with self.assertRaises(ValueError):
                fresh_judge.truth(i, "000000")
        for x in ("", "00000", "1000001", "000002", 0, None):
            with self.assertRaises(ValueError):
                fresh_judge.truth(0, x)

    def test_capture_contract(self):
        rows = fresh.questions()
        self.assertEqual(len(fresh.RULES), 8)
        self.assertEqual(len(set(p for _, _, p in rows)), 192)
        self.assertEqual([(t, x) for t, x, _ in rows],
                         [(f"v{i}", x) for i in range(8) for x in fresh.split()[0]])
        for t, x, prompt in rows:
            data, rule, suffix = prompt.splitlines()[-3:]
            self.assertEqual(rule, fresh.RULES[int(t[1])])
            self.assertEqual(suffix, "Answer:")
            items = data.removeprefix("Doors: ").removesuffix(".").split(", ")
            self.assertEqual([s.split()[0] for s in items],
                             "kitchen garage attic porch cellar office".split())
            self.assertEqual("".join({"closed": "0", "open": "1"}[s.split()[1]]
                                     for s in items), x)
        self.assertEqual(fresh.signature(),
                         "af36e6b7c50f702a70bd6154adb1d5aaf84bd6794fd096087b1b699aafac72f4")

    def test_without_examiner(self):
        probe = ("import sys; sys.path.insert(0, '.'); sys.modules['fresh_judge'] = None; "
                 "import fresh; print(fresh.signature())")
        result = subprocess.check_output([sys.executable, "-I", "-B", "-S", "-c", probe],
                                         cwd=Path(__file__).resolve().parent, text=True)
        self.assertEqual(result.strip(), fresh.signature())


if __name__ == "__main__":
    unittest.main()
