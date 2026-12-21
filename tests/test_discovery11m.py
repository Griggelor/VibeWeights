import unittest

from vibeweights.discovery11m import Discovery, fit
from vibeweights.development11m import Course
from vibeweights.meaning11m import evidence, question
from vibeweights.school10 import digest


class DiscoveryTests(unittest.TestCase):
    def test_equal_values_do_not_create_a_threshold(self):
        self.assertIsNone(fit([2., 2.], [1, 0]))
        self.assertEqual(fit([1., 1., 2.], [1, 1, 0]), (0, 1., 1))
        self.assertEqual(fit([1., 1., 2.], [0, 0, 1]), (0, 1., 0))

    def test_expression_without_semantic_names_and_prospective_selection(self):
        d = Discovery(True)
        for i in range(47):
            x = {"p": (-1.)**i, "r": (-1.)**(i//2)}
            d.observe(x, int(x["p"] != x["r"]), .5)
            self.assertIsNone(d.selected)
        d.observe({"p": -1., "r": -1.}, 0, .5)
        self.assertEqual(d.selected, 0)
        self.assertEqual(d.predict({"p": -1., "r": 1.}, .5), 1)
        self.assertEqual(d.predict({"p": 1., "r": 1.}, .5), 0)

    def test_old_proposals_can_lose_to_the_neural_model(self):
        d = Discovery(False)
        for i in range(48):
            d.observe({"arbitrary": float(i%2)}, i%2, .5)
        self.assertEqual(d.selected, 0)
        for i in range(16):
            d.observe({"arbitrary": float(i%2)}, 1-i%2, float(1-i%2))
        self.assertIsNone(d.selected)

    def test_growth_has_no_four_proposal_cap(self):
        d = Discovery(True)
        for i in range(192):
            d.observe({"u": float(i%5), "v": float(i%7)}, i%2, .7)
        self.assertEqual(len(d.rules), 6)
        for i, rule in enumerate(d.rules):
            for operand in rule["expr"][1:]:
                if type(operand) is int:
                    self.assertLess(operand, i)

    def test_arithmetic_has_no_absolute_value_or_named_inputs(self):
        for depth in ("deep", "flat"):
            d = Discovery(True, depth=depth)
            for i in range(128):
                d.observe({"r": i % 4, "s": i % 3}, int(i % 4 == i % 3), .5)
            for rule in d.rules:
                op, u, v = rule["expr"]
                self.assertIn(op, ("raw", "add", "sub", "mul"))
                if depth == "flat":
                    self.assertFalse(any(type(k) is int for k in (u, v)))

    def test_withdrawal_rebuilds_programs(self):
        base = dict(shared=[[.2, -.3, .7, .1]])
        c = Course(base, "private", "compose")
        rows = [[question("See", 5+i, 7, [("sinkt", 1)]), [0, int(4+i > 7)]]
                for i in range(32)]
        block = dict(source="S", facts=[evidence("See", "sinkt", 7, 5, 1, -1, 0)],
                     offers={}, rows=rows)
        c.commit(block, parent=c.receipt, approved=digest(block))
        self.assertEqual(len(c.pupil.discovery[1].rules), 1)
        revised = c.withdraw(base, "S", "facts", 0, parent=c.receipt)
        self.assertFalse(revised.pupil.discovery[1].rules)
        self.assertEqual(Course.restore(base, "private", "compose", revised.save(),
                                        revised.receipt).save(), revised.save())
