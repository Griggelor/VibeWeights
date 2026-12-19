import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from world06 import WORLDS, experiment, tasks


class World06Tests(unittest.TestCase):
    def test_targets_and_balanced_contrasts(self):
        expected = {
            "positive": ["Unknown", "Unknown", "17", "17", "17", "Unknown", "Unknown", "17", "17", "21"],
            "negative": ["Unknown", "Unknown", "9", "9", "9", "Unknown", "Unknown", "17", "17", "21"],
        }
        for world in WORLDS:
            rows = list(tasks(world))
            self.assertEqual(len(rows), 10)
            self.assertEqual(len({r["prompt"] for r in rows}), 10)
            self.assertEqual([r["target"] for r in rows], expected[world])
            self.assertEqual([r["displayed"] for r in rows],
                             [[], ["M"], ["L"], ["L", "M"], ["M", "L"],
                              [], ["L"], ["M"], ["L", "M"], []])
            # Deleting the observed sentences makes the matched prompts identical.
            l_obs = (f"In room L, a copper cart starts at velocity 4. After 3 ticks its velocity is "
                     f"{7 if world == 'positive' else 1}. ")
            m_obs = "In room M, a copper cart starts at velocity 9. After 2 ticks its velocity is 9. "
            for i in range(5):
                self.assertEqual(rows[i]["prompt"].replace(l_obs, "").replace(m_obs, ""), rows[0]["prompt"])
            for i in range(5, 9):
                self.assertEqual(rows[i]["prompt"].replace(l_obs, "").replace(m_obs, ""), rows[5]["prompt"])
        with self.assertRaises(ValueError):
            list(tasks("invalid"))

    def test_strict_format_and_native_response(self):
        responses = iter([
            {"text": "No evidence.\nFinal: Unknown", "terminated": True, "tokens": 8},
            {"text": "No evidence.\nFinal: Unknown", "terminated": False},
            {"text": "Calculation.\nFinal: 17", "terminated": True},
            {"text": "Final: 17", "terminated": True},
            {"text": "Calculation.\nFinal: 17\nFinal: 17", "terminated": True},
            {"text": "Calculation.\nFinal: Unknown\nextra", "terminated": True},
            {"text": "Calculation.\nFinal: Unknown", "terminated": True},
            {"text": "Calculation.\nFinal: 017", "terminated": True},
            {"text": "Calculation.\nFinal: 17", "terminated": True},
            {"text": "Calculation.\nFinal: 21", "terminated": True},
        ])
        calls = []
        def ask(prompt):
            calls.append(prompt)
            return next(responses)
        result = experiment("positive", ask)
        self.assertEqual(result["native_calls"], 10)
        self.assertEqual(len(calls), 10)
        self.assertFalse(result["admission"])
        self.assertEqual(result["training_steps"], 0)
        self.assertEqual([r["strict"] for r in result["rows"]],
                         [True, False, True, False, False, False, True, False, True, True])
        self.assertEqual(result["rows"][0]["answer"]["tokens"], 8)

    def test_invalid_world_makes_no_calls(self):
        def ask(_):
            self.fail("must not call model")
        with self.assertRaises(ValueError):
            experiment("bad", ask)


if __name__ == "__main__":
    unittest.main()
