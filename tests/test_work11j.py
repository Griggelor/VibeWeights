"""Hand counts of PT11J training with and without available centers."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
try:
    from work11j import cost
finally:
    sys.path.pop(0)


def unit(i, radius=.35):
    return ((-i/100., 0., 0., 1.), radius, 0.)


def bank(n, chain):
    def entry(name, units):
        return name, ([1.]*5, [0.]*4), units
    states = {name: entry(name, ()) for name in ("once", "twice", "fresh")}
    states["narrow"] = entry("narrow", tuple(unit(i) for i in range(n)))
    states["wide"] = entry("wide", tuple(unit(i, .8) for i in range(n)))
    states["chain"] = entry("chain", chain)
    return states


class WorkTests(unittest.TestCase):
    def test_existing_neurons_and_repeated_examples(self):
        before = bank(2, (unit(0), unit(1)))
        after = bank(3, (unit(0), unit(1), unit(2), unit(3, .8), unit(4)))
        saved = deepcopy((before, after))
        # GWLG growth search 4*2+3*3+2*4, fits 4*(3+4+5).
        expected = dict(once=[4, 0, 0, 9], twice=[8, 0, 0, 9], fresh=[30, 0, 0, 9],
                        narrow=[4, 20, 1, 27], wide=[4, 20, 1, 27], chain=[20, 73, 3, 39])
        self.assertEqual(cost(before, after, "GWLG", 4, 15), expected)
        self.assertEqual(saved, (before, after))
        self.assertEqual(cost(*json.loads(json.dumps(saved)), "GWLG", 4, 15), expected)

    def test_last_step_is_fit_only_when_no_unused_center_remains(self):
        before = bank(0, ())
        after = bank(1, (unit(0), unit(1, .8), unit(2)))
        # G 0+3, W 2+6, G 2+9, W 0+9. L uses no radial features.
        self.assertEqual(cost(before, after, "GWGLW", 3, 3)["chain"], [18, 31, 3, 27])
        self.assertEqual(cost(before, after, "GWG"+"W"*100, 3, 3)["chain"],
                         [309, 922, 3, 27])

    def test_no_growth_and_varying_budgets(self):
        previous = bank(1, (unit(0),))
        current = bank(2, (unit(0),))
        current["fresh"] = ("reset", *current["fresh"][1:])
        self.assertEqual(cost(previous, current, "LL", 6, 24)["chain"], [24, 0, 0, 15])
        self.assertEqual(cost(previous, current, "L", 4, 4)["fresh"], [8, 0, 0, 9])

    def test_reject_inconsistent_schedule(self):
        before, after = bank(0, ()), bank(1, (unit(0),))
        for args in (("", 3, 3), ("X", 3, 3), (["G"], 3, 3), ("G", True, 3),
                     ("G", 4, 3), ("G", 0, 0), ("G", 3, 4.), ("GG", 4, 4),
                     ("L", 4, 4), ("W", 4, 4)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                cost(before, after, *args)

    def test_reject_moved_duplicate_reused_or_missing_centers(self):
        before = bank(2, (unit(0),))
        for chain in ((), (unit(0),), (unit(0), unit(0)), (unit(0), unit(1)),
                      (unit(1), unit(2)), (unit(0, .8), unit(2)), (unit(0), unit(2), unit(3))):
            with self.subTest(chain=chain), self.assertRaises(ValueError):
                cost(before, bank(3, chain), "G", 4, 4)
        with self.assertRaises(ValueError):
            cost(before, bank(3, (unit(0), unit(3))), "G", 1, 1)

    def test_reject_wrong_banks(self):
        before = bank(0, ())
        for defect in ("missing", "extra", "renamed", "unfunded", "shape"):
            after = bank(1, (unit(0),))
            if defect == "missing":
                del after["chain"]
            elif defect == "extra":
                after["extra"] = after["once"]
            elif defect == "renamed":
                after["chain"] = ("twice", *after["chain"][1:])
            elif defect == "unfunded":
                after["once"] = (*after["once"][:2], (unit(2),))
            else:
                after["once"][1][0].pop()
            with self.subTest(defect=defect), self.assertRaises(ValueError):
                cost(before, after, "G", 4, 4)
