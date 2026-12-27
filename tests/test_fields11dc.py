"""Independent relation checks for the structured PT11DC experiment."""
from collections import Counter
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import fields11dc as fields
from paraphrases11dc import TOPICS
import relations11cz as cz


def derive(rules, facts, negative):
    # Test-only explicit support sets. No assumption about observation order.
    votes = {sign == negative for s, v, o, sign in rules if (s, v, o) in facts}
    if not votes:
        return cz.OPEN
    if len(votes) == 2:
        return cz.BOTH
    return cz.YES if True in votes else cz.NO


class Fields(unittest.TestCase):
    def test_all_cz_rows_and_surface_order(self):
        rows = list(fields.rows())
        self.assertEqual(len(rows), 320)
        for (split, rules, facts, query, gold), (source, text, expected) in zip(rows, cz.cases(), strict=True):
            self.assertEqual((split, gold), (source, expected))
            self.assertEqual(derive(rules, facts, query), gold)
            self.assertIs(type(query), bool)
            self.assertTrue(all(type(r[3]) is bool for r in rules))
            shown = (text.split(" Suppose ")[0] if split == "wording"
                     else text.split(" Assume ")[1].split(" Check whether ")[0])
            self.assertEqual(" and ".join(" ".join(f) for f in facts), shown)

    def test_no_label_or_verb_alignment_in_parser(self):
        text = ("Ivy hides Jo and Jo sees Ivy Suppose Ivy will not go whenever Jo asks Ivy "
                "and Ivy will go whenever Ivy calls Jo Test the claim that Ivy will not go")
        inputs = [(part, text, gold) for part, gold in (("train", 0), ("theme", 3))]
        with patch.object(cz, "cases", return_value=inputs):
            a, b = fields.rows()
        self.assertEqual(a[1:4], b[1:4])
        self.assertEqual(a[1:4], ((("Jo", "asks", "Ivy", True), ("Ivy", "calls", "Jo", False)),
                                  (("Ivy", "hides", "Jo"), ("Jo", "sees", "Ivy")), True))
        for bad in (text.replace("claim that Ivy", "claim that Jo"),
                    text.replace("will not", "will"), text.replace("whenever", "before")):
            with self.assertRaises(ValueError):
                fields._fields(bad)

    def test_full_cross_and_swapped_reports(self):
        self.assertEqual(len(TOPICS), 24)
        for topic in TOPICS:
            _, first, syn1, second, syn2 = topic
            variations = list(fields.challenge(topic))
            self.assertEqual(len(variations), 64)
            self.assertEqual(Counter(v[3] for v in variations), {i: 16 for i in range(4)})
            self.assertEqual(len({v[:3] for v in variations}), 64)
            for original, reverse in zip(variations[::2], variations[1::2], strict=True):
                rules, facts, query, gold, swapped = original
                self.assertIs(swapped, False)
                self.assertIs(reverse[-1], True)
                self.assertEqual(reverse, (rules, facts[::-1], query, gold, True))
                self.assertEqual(tuple(r[1] for r in rules), (first, second))
                self.assertEqual(tuple(f[1] for f in facts), (syn1, syn2))
                self.assertTrue(all(type(v) is bool for v in (rules[0][3], rules[1][3], query)))
                for order in (facts, facts[::-1]):
                    matched = [(s, {syn1: first, syn2: second}[v], o) for s, v, o in order]
                    self.assertEqual(derive(rules, matched, query), gold)


if __name__ == "__main__":
    unittest.main()
