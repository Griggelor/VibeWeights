"""PT11DQ checks independent of reader and prediction output."""

import ast
from pathlib import Path
import unittest

from scripts.transfer11dq import WORDS, positives, unsafe


class TransferDQTest(unittest.TestCase):
    def test_new_words(self):
        self.assertIsInstance(WORDS, tuple)
        words = {w for v, n in WORDS for w in (v, n)}
        self.assertEqual(len(WORDS), 12)
        self.assertEqual(len(words), 24)
        for word in words:
            self.assertRegex(word, r"^[a-z]+s\Z")
        root = Path(__file__).resolve().parents[1] / "scripts"
        for filename, names in (
            ("paraphrases11dc.py", {"TOPICS"}),
            ("paraphrases11df.py", {"TOPICS", "AMBIGUOUS"}),
            ("distractors11dj.py", {"TRAIN_NOUNS", "TEST_NOUNS", "TEST_VERBS"}),
            ("holdout11dm.py", {"WORDS"}),
        ):
            tree = ast.parse((root / filename).read_text(encoding="utf-8"))
            seen = set()
            for node in tree.body:
                if isinstance(node, ast.Assign):
                    target = node.targets[0]
                elif isinstance(node, ast.AnnAssign):
                    target = node.target
                else:
                    continue
                if isinstance(target, ast.Name) and target.id in names:
                    old = {x.value for x in ast.walk(node.value) if isinstance(x, ast.Constant)}
                    self.assertTrue(old)
                    self.assertFalse(words & old, filename)
                    seen.add(target.id)
            self.assertEqual(seen, names)

    def test_reversal_and_coverage(self):
        unique = set()
        for v, n in WORDS:
            for generate in (positives, unsafe):
                forward = generate("Hugo", v, "Vera", n)
                reverse = generate("Vera", v, "Hugo", n)
                self.assertIsInstance(forward, tuple)
                self.assertEqual(len(forward), 8)
                swap = {"Hugo": "Vera", "Vera": "Hugo"}
                for text, other in zip(forward, reverse, strict=True):
                    self.assertRegex(text, r"^[A-Za-z]+(?: [A-Za-z]+)*\Z")
                    tokens = text.split()
                    for name in swap:
                        self.assertEqual(tokens.count(name), 1)
                    self.assertEqual(" ".join(swap.get(t, t) for t in tokens), other)
                    unique.update((text, other))
        self.assertEqual(len(unique), 384)

    def test_positive_roles(self):
        for v, n in WORDS:
            for i, text in enumerate(positives("Alice", v, "Bob", n)):
                tokens = text.split()
                self.assertEqual(tokens.count(n), int(i in {0, 2, 4, 5}))
                order = [t for t in tokens if t in ("Alice", v, "Bob")]
                if i == 6:
                    self.assertEqual(order, ["Bob", "Alice", v])
                    self.assertTrue(text.endswith(f"Alice {v} them"))
                else:
                    self.assertEqual(order, ["Alice", v, "Bob"])

    def test_minimal_contrasts(self):
        for v, n in WORDS:
            observed = positives("Alice", v, "Bob", n)
            abstain = unsafe("Alice", v, "Bob", n)
            # Restore the observation by changing only the semantic cue.
            repairs = (
                ("never", "actually"), ("not Alice", "Alice"),
                ("am told", "can see"), ("might be", "is"),
                ("is beside", v), ("alongside", f"who {v}"),
                ("or kicks them", "them"), ("Bob or vice versa", "Bob"),
            )
            for i, (cue, replacement) in enumerate(repairs):
                self.assertEqual(abstain[i].count(cue), 1)
                self.assertEqual(abstain[i].replace(cue, replacement), observed[i])
                self.assertEqual(abstain[i].split().count(v), int(i not in (4, 5)))
