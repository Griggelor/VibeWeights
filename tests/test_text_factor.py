import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from text_factor_trial import run, dataset, TextFactor
from text_factor_guard import audit, infer_roles, guarded


class TestTextFactor(unittest.TestCase):
    def test_trial_and_guard(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "trial"
            r = run(out)
            guard = audit(out)
        self.assertTrue(r["cold_exact"])
        for seed, scores in r["scores"].items():
            for stage in ("learned", "revised", "withdrawn"):
                self.assertEqual(scores[stage]["new"], 16)
                self.assertEqual(scores[stage]["other"], 56)
            self.assertEqual(scores["learned"]["controls"], 4)
            self.assertEqual(sum(row["target"] == row["guarded"] for row in guard[seed][:71]), 71)
            self.assertEqual(guard[seed][72]["target"], next(x["target"] for x in r["probes"]
                if x["world"] == "Avero" and "Welle" in x["text"]))
            self.assertEqual(guard[seed][71]["target"], next(x["target"] for x in r["probes"]
                if x["world"] == "Bordin" and "Stern" in x["text"]))

    def test_no_hidden_labels_and_reject_bad_update(self):
        examples, _ = dataset()
        model = TextFactor.initialize(examples, 11)
        self.assertEqual(len(model.weights), 16)
        self.assertEqual(set(model.labels), {"Glas", "Kupfer"})
        self.assertFalse({"glas", "kupfer"}.intersection(model.weights))
        before = model.weights.copy()
        with self.assertRaises(ValueError):
            model.update(examples, 10, only="avero")
        self.assertEqual(before, model.weights)
        roles = infer_roles(model, examples)
        self.assertEqual(guarded(model, roles, "Elvo und Hiru"), "Unknown")
