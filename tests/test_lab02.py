import unittest

from lab01_velocity import lesson
from lab02_numbers import ARMS, WORLDS, cases, experiment


class TestNumbers(unittest.TestCase):
    def test_laws(self):
        for world, sign in zip(WORLDS, (1, -1)):
            items = list(cases(world))
            self.assertEqual(len(items), 9)
            self.assertEqual([x[-1] for x in items[:6]],
                             [5+sign]*3 + [5+sign*2]*2 + [4+sign])
            matches = []
            for start in (1, -1):
                for factor in (1, -1):
                    steps = [start*factor**i for i in range(3)]
                    if steps[0] == sign and sum(steps[:2]) == 0:
                        matches.append(4 + sum(steps))
            self.assertEqual(matches, [items[5][-1]])

    def test_pairing(self):
        for w in WORLDS:
            r = experiment(w, lambda text: (dict(text="Unknown", terminated=True), {}))
            self.assertEqual(r["native_calls"], 27)
            self.assertEqual(sum(v["outcome"]=="correct" for v in r["rows"]), 3)
            for i in range(0,27,3):
                group = r["rows"][i:i+3]
                self.assertEqual(len({x["prompt"].rsplit("\n",1)[0] for x in group}), 1)
                self.assertEqual(group[0]["prompt"].replace("Unknown","None"),group[1]["prompt"])
            for i, stage, ix in ((18,"two",0),(21,"two",3),(24,"foreign",0)):
                self.assertEqual(r["rows"][i]["prompt"], list(lesson(w,stage))[ix]["prompt"])

    def test_wrong_numbers(self):
        r = experiment("negative", lambda p: (dict(text="0", terminated=True), {}))
        self.assertEqual(r["rows"][-1]["outcome"], "unsupported")
        self.assertEqual(r["rows"][0]["outcome"], "wrong_number")
