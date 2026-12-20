import random
import unittest

from vibeweights.questions09 import Hypothesis, information_gain, predict, select_question, update


def model():
    return (Hypothesis("a", .5, {"same": {"x": 1}, "split": {"x": 1}, "test": {"x": 1}}),
            Hypothesis("b", .5, {"same": {"x": 1}, "split": {"y": 1}, "test": {"y": 1}}))


class QuestionTests(unittest.TestCase):
    def test_information_and_fixed(self):
        h = model()
        self.assertAlmostEqual(information_gain(h, "same"), 0)
        self.assertAlmostEqual(information_gain(h, "split"), 1)
        self.assertEqual(select_question(h, ["same", "split"], "information")[0], "split")
        self.assertEqual(select_question(h, ["same", "split"], "fixed")[0], "split")
        self.assertEqual(select_question(h, ["same", "split"], "random", random.Random(3)),
                         select_question(h, ["same", "split"], "random", random.Random(3)))

    def test_transfer_conflict_missing_and_abstention(self):
        h = model()
        self.assertIsNone(predict(h, (.5, .5), "test")[0])
        posterior, status = update(h, "split", "y")
        self.assertEqual(status, "updated")
        self.assertEqual(predict(h, posterior, "test")[0], "y")
        for observation, expected in ((None, "missing"), ("z", "conflict")):
            posterior, status = update(h, "split", observation)
            self.assertEqual(status, expected)
            with self.assertRaises(ValueError):
                predict(h, posterior, "test")

    def test_soft_predictions_and_renaming(self):
        h = (Hypothesis("a", .5, {"q": {"x": .8, "y": .2}}),
             Hypothesis("b", .5, {"q": {"x": .2, "y": .8}}))
        self.assertGreater(information_gain(h, "q"), 0)
        self.assertLess(information_gain(h, "q"), 1)
        self.assertEqual(select_question(tuple(reversed(h)), ["q"], "information")[0], "q")
        self.assertEqual(update(h, "q", "x")[0], (.8, .2))

    def test_hidden_outside_rule_can_cause_false_confidence(self):
        # An outside rule can mimic an in-model observation and disagree at
        # transfer; no observation-only selector can detect this in general.
        h = model()
        posterior, status = update(h, "split", "x")
        answer, confidence = predict(h, posterior, "test")
        hidden_transfer_truth = "z"
        self.assertEqual(status, "updated")
        self.assertEqual(confidence, 1)
        self.assertNotEqual(answer, hidden_transfer_truth)

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            information_gain((Hypothesis("a", 1, {"q": {"x": .5}}),), "q")
        with self.assertRaises(ValueError):
            select_question(model(), ["same", "same"], "information")
        with self.assertRaises(ValueError):
            predict(model(), (1.1, -.1), "test")


if __name__ == "__main__":
    unittest.main()
