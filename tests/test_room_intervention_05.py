import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from room_intervention_05 import tasks, observation, experiment, ROOMS, WORLDS


class TestIntervention(unittest.TestCase):
    def test_matched_inputs(self):
        for world, goals in zip(WORLDS, (("11", "5"), ("5", "11"))):
            values = {r: observation(world, r) for r in ROOMS}
            rows = list(tasks(world, values))
            self.assertEqual(len(set(x["prompt"] for x in rows)), 10)
            for i, goal in enumerate(goals):
                group = rows[5*i:5*i+5]
                self.assertEqual([x["target"] for x in group], [goal, "Unknown", goal, goal, "Unknown"])
                own, other = values[ROOMS[i]], values[ROOMS[1-i]]
                for j in (2, 3):
                    self.assertEqual(group[j]["prompt"].replace(other+" ", ""), group[0]["prompt"])
                    self.assertEqual(group[j]["prompt"].replace(own+" ", ""), group[1]["prompt"])
                self.assertEqual(group[1]["prompt"].replace(other+" ", ""), group[4]["prompt"])
            with self.assertRaises(ValueError):
                list(tasks(world, {}))

    def test_termination(self):
        values = {r: observation("positive", r) for r in ROOMS}
        for text, end, hits in (("Explanation\nFinal: Unknown", True, 4),
                                ("Explanation\nFinal: Unknown", False, 0),
                                ("Final: 5\nFinal: Unknown", True, 0)):
            r = experiment("positive", values, lambda _: dict(text=text, terminated=end))
            self.assertEqual(sum(row["strict"] for row in r["rows"]), hits)
