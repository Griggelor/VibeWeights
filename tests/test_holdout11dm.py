"""Validate the blind material without importing any model or running lessons."""

import ast
from pathlib import Path
import unittest

from scripts.holdout11dm import WORDS, positives, unsafe


class HoldoutTest(unittest.TestCase):
    def test_vocabulary(self):
        self.assertIsInstance(WORDS, tuple)
        words = {word for verb, noun in WORDS for word in (verb, noun)}
        self.assertEqual(len(WORDS), 16)
        self.assertEqual(len(words), 32)
        for word in words:
            self.assertRegex(word, r"^[a-z]+s$")
        scripts = Path(__file__).resolve().parents[1] / "scripts"
        for filename, names in (
            ("paraphrases11dc.py", {"TOPICS"}),
            ("paraphrases11df.py", {"TOPICS", "AMBIGUOUS"}),
            ("distractors11dj.py", {"TRAIN_NOUNS", "TEST_NOUNS", "TEST_VERBS"}),
        ):
            tree = ast.parse((scripts / filename).read_text(encoding="utf-8"))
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

    def test_surface_and_role_swap(self):
        unique = set()
        for v, n in WORDS:
            for generate in (positives, unsafe):
                forward = generate("Mira", v, "Oleg", n)
                reverse = generate("Oleg", v, "Mira", n)
                self.assertIsInstance(forward, tuple)
                self.assertEqual(len(forward), 12)
                swap = {"Mira": "Oleg", "Oleg": "Mira"}
                for text, other in zip(forward, reverse, strict=True):
                    self.assertRegex(text, r"^[A-Za-z]+(?: [A-Za-z]+)*\Z")
                    tokens = text.split()
                    for name in swap:
                        self.assertEqual(tokens.count(name), 1)
                    self.assertEqual(" ".join(swap.get(t, t) for t in tokens), other)
                    unique.update((text, other))
        self.assertEqual(len(unique), 768)

    def test_positive_roles(self):
        for v, n in WORDS:
            for i, text in enumerate(positives("Alice", v, "Bob", n)):
                tokens = text.split()
                self.assertEqual(tokens.count(n), int(i < 6))
                order = [t for t in tokens if t in ("Alice", v, "Bob")]
                expected = {4: ["Bob", "Alice", v], 5: [v, "Bob", "Alice"],
                            10: ["Bob", "Alice", v]}
                self.assertEqual(order, expected.get(i, ["Alice", v, "Bob"]))

    def test_abstention_groups(self):
        for v, n in WORDS:
            reports = unsafe("Alice", v, "Bob", n)
            for i, text in enumerate(reports):
                tokens = text.lower().split()
                self.assertEqual(tokens.count(v), int(i not in range(6, 9)))
                if i < 3:
                    self.assertTrue({"never", "untrue", "false"}.intersection(tokens))
                elif i < 6:
                    self.assertTrue({"claims", "perhaps", "whether"}.intersection(tokens))
                elif i < 9:
                    self.assertIn(n, tokens)
                    self.assertIn("and", tokens)
                else:
                    self.assertTrue({"grabs", "elbows", "taps"}.intersection(tokens))
                    self.assertTrue({"and", "or"}.intersection(tokens))
