import copy
import json
import math
import unittest

from vibeweights.method11m import Learner


class LearnerTests(unittest.TestCase):
    def test_prediction_is_read_only_and_bounded(self):
        model = Learner()
        for i in range(50):
            model.learn({"x": i % 3 - 1, "late": i}, i % 2)
        before = model.state()
        p = model.predict({"x": 1e300, "new": -3.0})
        self.assertTrue(0 <= p <= 1)
        self.assertEqual(before, model.state())
        self.assertEqual(p, model.predict({"new": -3.0, "x": 1e300}))

    def test_growth_is_recursive_and_scored_out_of_sample(self):
        model = Learner()
        for i in range(100):
            model.learn({"x": 1.0, "recurring": (i % 3) - 1.0}, i % 2)
        state = model.state()
        self.assertGreaterEqual(len(state["units"]), 2)
        self.assertEqual(state["units"][0]["parent"], -1)
        self.assertEqual(state["units"][1]["parent"], 0)
        self.assertEqual(model.stats()["versions"], len(state["units"]) + 1)
        self.assertGreater(state["methods"][1]["age"], 0)
        self.assertGreater(state["methods"][0]["age"], state["methods"][1]["age"])

    def test_methods_can_be_selected_again(self):
        model = Learner()
        selected_before = {0}
        reused = False
        for i in range(500):
            a = -1 if i % 4 < 2 else 1
            b = -1 if i % 2 else 1
            old = model.stats()["selected"]
            model.learn({"a": a, "b": b, "v": i % 13 - 6}, int(a * b > 0))
            new = model.stats()["selected"]
            if new != old:
                reused |= new in selected_before
                selected_before.add(new)
        self.assertGreater(model.stats()["switches"], 0)
        self.assertTrue(reused)

    def test_reference_is_identical_with_and_without_growth(self):
        grown, reference = Learner(), Learner(grow=False)
        for i in range(100):
            x = {f"k{i % 7}": (-1.0) ** i, "common": 2.0}
            grown.learn(x, i % 2)
            reference.learn(x, i % 2)
        self.assertEqual(grown.state()["methods"][0], reference.state()["methods"][0])
        self.assertEqual(reference.stats()["versions"], 1)
        self.assertEqual(reference.stats()["units"], 0)

    def test_json_deepcopy_and_new_features(self):
        model = Learner()
        for i in range(35):
            model.learn({f"feature_{i}": 1.0}, i % 2)
        clone = copy.deepcopy(model)
        encoded = json.dumps(model.state(), sort_keys=True, allow_nan=False)
        self.assertEqual(json.loads(encoded), model.state())
        self.assertEqual(model.state(), clone.state())
        clone.learn({"another": 2.0}, 1)
        self.assertNotEqual(model.state(), clone.state())
        self.assertEqual(model.stats()["features"], 35)
        state = model.state()
        state["methods"][0]["weights"].clear()
        self.assertNotEqual(state, model.state())

    def test_invalid_target_and_nonfinite_values(self):
        model = Learner()
        with self.assertRaises(ValueError):
            model.learn({}, 2)
        model.learn({"inf": math.inf, "nan": math.nan}, 1)
        self.assertTrue(math.isfinite(model.predict({"x": math.inf})))
        json.dumps(model.state(), allow_nan=False)


if __name__ == "__main__":
    unittest.main()
