"""Independent checks for the tiny word decoder and matched-prefix experiment."""
import unittest
import numpy as np

import study11bi as lab
from vibeweights.language11bi import generate, encode


class LanguageTest(unittest.TestCase):
    def test_free_word_and_end(self):
        lex = ["<other>", "rot"]
        out = ["ja", "nein", "<end>"]
        weights = np.zeros((4, 7, 3))
        weights[3, -1, 1] = 4
        weights[1, -1, 0] = 5
        weights[0, -1, 2] = 2
        model = lex, out, weights
        self.assertEqual(generate(model, ["rot", "rot"]), ["nein", "ja", "<end>"])
        weights[3, -1, 2] = 6
        self.assertEqual(generate(model, ["rot", "rot"]), ["<end>"])
        weights[:] = 0
        self.assertEqual(generate(model, ["rot", "rot"]), ["ja"]*12)

    def test_neutrality_clipping_and_plausibility(self):
        p = np.array([.01, .01, .98])
        q = np.array([.95, .04, .01])
        np.testing.assert_array_equal(lab.contrast(p, q), [1, 1, -1])
        np.testing.assert_array_equal(lab.boost(p, lab.contrast(p, p)), p)
        z = lab.boost(q, lab.contrast(p, q))
        self.assertAlmostEqual(z[1]/z[2], 4)
        self.assertAlmostEqual(z[0]/z[1], .95*np.e/.04)

    def test_cyclic_same_position(self):
        ids = [(0, 0), (0, 1), (1, 0), (1, 1)]
        p = np.full((4, 2), .5)
        q = np.array([[.6,.4], [.7,.3], [.2,.8], [.4,.6]])
        y = lab.targets((p, q, p), ids)
        np.testing.assert_allclose(y["shuffled"], lab.boost(q, lab.contrast(p, q)[[2,3,0,1]]))

    def test_prompt_split_and_rule(self):
        train, adapt, exam = lab.corpus(15101, True)
        self.assertEqual((len(train), len(adapt), len(exam)), (52, 52, 20))
        self.assertFalse({tuple(y) for _, y in train} & {tuple(y) for _, y in exam})
        for (_, current), y in exam:
            weather, _, _, ship, _, _, flag = current.split()
            self.assertEqual(y[2], ship)
            direction = dict(rot="nord", blau="ost", grün="süd", gelb="west", unbekannt="offen")
            self.assertEqual(y[0], "sperre" if weather == "sturm" else direction[flag])
            self.assertEqual(y[6], "sturm" if weather == "sturm" else flag)

    def test_same_generated_prefix_even_after_error(self):
        train, adapt, _ = lab.corpus(15101, True)
        vocab, out, w = model = lab.lesson(train, 15101)
        x, last, (p, q, r), ids = lab.trace(model, adapt)
        np.testing.assert_array_equal(p, r)
        rollout = [generate(model, prompt) for prompt in adapt]
        self.assertNotEqual(rollout, [y for _, y in train])
        for k, (i, j) in enumerate(ids):
            self.assertEqual(out[p[k].argmax()], rollout[i][j])
            self.assertEqual(last[k], out.index(rollout[i][j-1]) if j else len(out))
            logits = np.asarray(encode(vocab, adapt[i], True)) @ w[last[k]]
            np.testing.assert_allclose(q[k], np.exp(logits)/np.exp(logits).sum())

    def test_content_is_not_layout(self):
        y = ["nord", "für", "nera", ",", "grund", ":", "rot", ".", "<end>"]
        for pos in (0, 2, 6):
            damaged = list(y)
            damaged[pos] = "ost"
            metrics = lab.score([([], y)], [damaged])
            self.assertEqual((metrics["content"], metrics["form"], metrics["exact"]), (0, 1, 0))
        result = lab.score([([], y)], [y[:-1]])
        self.assertEqual((result["content"], result["ended"], result["exact"]), (1, 0, 0))

    def test_no_targets_in_worker(self):
        import json
        from unittest.mock import patch
        train, _, exam = lab.corpus(15102, True)
        model = lab.lesson(train, 15102)
        requests = [turns for turns, _ in exam]
        native = lab.subprocess.run

        def inspect(*args, **kwargs):
            payload = json.loads(kwargs["input"])
            self.assertEqual(set(payload), {"vocab", "output", "requests", "weights", "order"})
            self.assertEqual(payload["requests"], requests)
            self.assertEqual(payload["output"], sorted(set(payload["output"])))
            self.assertFalse(any(" ".join(y) in kwargs["input"] for _, y in exam))
            return native(*args, **kwargs)

        with patch.object(lab.subprocess, "run", inspect):
            rows = lab.isolated(model, {"frozen": model[2], "epic": model[2]}, requests)
        self.assertEqual(rows["frozen"], rows["epic"])
        self.assertEqual(rows["frozen"], [generate(model, t) for t in requests])
        self.assertTrue(any(y != target for y, (_, target) in zip(rows["frozen"], exam)))

    def test_real_worker_and_criterion(self):
        result = lab.trial(15101, True)
        self.assertEqual(result["tokens"], 468)
        self.assertEqual(result["changes"]["repeat"], 0)
        self.assertGreater(result["changes"]["epic"], 0)
        self.assertEqual(result["scores"]["retrieval"]["exact"], 0)
        self.assertGreater(result["scores"]["epic"]["exact"], result["scores"]["review"]["exact"])
        self.assertTrue(lab.clears(result))
        result["diagnostic"]["repaired"] = 0
        self.assertFalse(lab.clears(result))


if __name__ == "__main__":
    unittest.main()
