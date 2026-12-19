import unittest

from lab01_velocity import WORLDS, STAGES, lesson, velocity, assess, experiment


class TestLesson(unittest.TestCase):
    def test_oracle(self):
        for v in range(-4, 6):
            for n in range(6):
                for a in (-1, 1):
                    for reverse in (True, False):
                        self.assertEqual(velocity(v,n,a,reverse), v+n*a*(-1 if reverse else 1))
        with self.assertRaises(ValueError):
            velocity(2,-1,1)

    def test_no_hidden_sign(self):
        for stage in ("before", "removed"):
            prompts = [[q["prompt"] for q in lesson(w, stage)] for w in WORLDS]
            self.assertEqual(*prompts)
        for w in WORLDS:
            self.assertEqual(list(lesson(w,"before")), list(lesson(w,"removed")))
            self.assertEqual([q["expected"] for q in lesson(w,"foreign")], ["unknown"]*3+["7"])
            self.assertEqual([q["actual"] for q in lesson(w,"two")],
                             [4,3,4,7] if w=="positive" else [2,-3,6,7])

    def test_strict(self):
        for text, done, result in [("4.",True,"correct"),("4",False,"truncated"),
                                   ("Unknown",True,"false_unknown"),("v=4",True,"format")]:
            self.assertEqual(assess(dict(text=text,terminated=done),"4"),result)
        r=experiment("positive",lambda p:(dict(text="Unknown",terminated=True),[0.0]))
        self.assertEqual(r["native_calls"],20)
        self.assertEqual(sum(row["outcome"]=="correct" for row in r["rows"]),9)
