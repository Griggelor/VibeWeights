"""Probe the boundary after both purchases but before final GG accounting."""
from unittest import TestCase

from scripts import horizon11gg as lab


class FinalizedPurchases(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = lab.fr.fit.load()
        cls.learner = lab.gc.load()[0]
        cls.predictor = lab.gc.fy.load()[0]
        cls.item = next(lab.gc.cases([816]))

    def run_one(self, edit=None):
        def incoming():
            for i, block in enumerate(lab.gc.traffic(816, self.item[1], self.item[-2])):
                if i == 19 and edit:
                    edit(job)
                yield block
        job = lab.Work(self.models, self.learner, self.item, incoming())
        return lab.group((job,), self.predictor)

    def test_receipt_mutation_while_reading_last_block_never_yields_results(self):
        def damage(w):
            self.assertTrue(w.early[w.first].replies)
            w.early[w.first].replies.clear()

        with self.assertRaises((ValueError, ArithmeticError)):
            self.run_one(damage)

    def test_replacing_earlier_answers_after_replanning_is_detected(self):
        def damage(w):
            w.early[w.first].model = w.parent

        with self.assertRaises((ValueError, ArithmeticError)):
            self.run_one(damage)

    def test_missing_prefix_application_is_detected_before_reporting(self):
        def damage(w):
            w.prefix.clear()

        with self.assertRaises((ValueError, ArithmeticError)):
            self.run_one(damage)
