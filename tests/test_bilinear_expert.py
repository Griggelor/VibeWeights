import json
import math
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from bilinear_trial import BilinearExpert, TRAIN, HELD, execute


class TestFactors(unittest.TestCase):
    def test_derivative(self):
        def objective(x):
            return math.log1p(math.exp(-x * 0.7))
        expert = BilinearExpert([0.3], [0.7])
        step = 1e-6
        numeric = (objective(0.3 + step) - objective(0.3 - step)) / (2 * step)
        expert.step([(0, 0, 1)], rate=0.25)
        self.assertAlmostEqual((0.3 - expert.rooms[0]) / 0.25, numeric, places=8)

    def test_inputs(self):
        e = BilinearExpert.create(6, 11)
        self.assertEqual(e.predict(-1, 0), 0)
        self.assertEqual(e.predict(0, 99), 0)
        with self.assertRaises(ValueError):
            e.step([(1, 0, 1)], local_room=0)
        with self.assertRaises(ValueError):
            e.withdraw(-1)
        self.assertFalse(set(TRAIN) & set(HELD))
        for i in range(6):
            for axis in (0, 1):
                self.assertEqual(sum(pair[axis] == i for pair in HELD), 2)

    def test_learning_and_locality(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work) / "run"
            report = execute(folder)
            weights = json.loads((folder / "weights.json").read_text())
        self.assertTrue(report["cold_exact"])
        for name, stages in weights.items():
            self.assertEqual(stages["clone"], stages["parent"])
            self.assertNotEqual(stages["learned"], stages["parent"])
            for state in ("local", "withdrawn"):
                self.assertEqual(stages[state]["symbols"], stages["learned"]["symbols"])
                self.assertEqual(stages[state]["rooms"][1:], stages["learned"]["rooms"][1:])
                self.assertEqual(report["scores"][name][state]["other_flips"], 0)
            self.assertEqual(stages["withdrawn"]["rooms"][0], 0)
            self.assertEqual(report["predictions"][name]["withdrawn"][:6], [0]*6)
            if not name.startswith("exception-"):
                self.assertEqual(report["scores"][name]["learned"]["new_pairs"], 12)
                self.assertEqual(report["scores"][name]["local"]["changed_new"], 2)

    def test_capacity_reference(self):
        from bilinear_trial import train, predict, CELLS
        from factor_capacity import experiment
        original = predict(train()[0])
        for row in experiment():
            if row["rank"] == 1:
                answers = original[f"{row['family']}-{row['seed']}"]["learned"]
                cells = TRAIN if row["split"] == "train" else HELD
                self.assertEqual(row["predictions"], [answers[CELLS.index(p)] for p in cells])
