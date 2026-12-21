import itertools
from pathlib import Path
import sys
import unittest

from vibeweights.curriculum10 import Calibration, Curriculum, Stage, transform

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
try:
    import trial_curriculum10 as lab
    from trial_school10 import verify
finally:
    sys.path.pop(0)


class TransferTest(unittest.TestCase):
    def test_roundtrip_all_signed_permutations(self):
        for axes in Calibration.infer("w",()).alternatives:
            received = tuple(("w",x,transform(x,axes)) for x in lab.BASIS)
            for i, count in enumerate((48,8,2,1)):
                decoder = Calibration.infer("w",received[:i])
                self.assertEqual(len(decoder.alternatives),count)
                x = (.25,-3.,2.)
                self.assertEqual(decoder.decode("w",transform(x,axes)),x if i==3 else None)

    def test_invalid_facts_and_inputs(self):
        a,b,_ = lab.BASIS
        for observations in ((("x",a,a),),(("w",a,a),("w",a,b)),(("w",a,(1,1,1)),)):
            with self.assertRaises(ValueError):
                Calibration.infer("w",observations)
        with self.assertRaises(ValueError):
            lab.calibrate("east",3).decode("west",a)
        with self.assertRaises(ValueError):
            transform((0,1,float("nan")),(1,2,3))
        with self.assertRaises(ValueError):
            transform(a,(-1,1,3))

    def test_demonstrations_must_cover_four_inputs(self):
        rows = [(a,b,a*b) for a,b in lab.PAIRS]
        for demos in (rows[:-1],rows+[(0,1,1)],rows+[(1,1,False)]):
            with self.assertRaises(ValueError):
                Stage.learn("demo",demos)
        self.assertEqual(Stage.learn("demo",rows),Stage.learn("demo",reversed(rows)))
        with self.assertRaises(ValueError):
            Curriculum(lab.COURSES["joint"]).teach("final","demo",rows)

    def test_dependency_retraction_and_replacement(self):
        graph, _ = lab.lessons("sequence")
        no_first = graph.withdraw(graph.middle.source)
        self.assertIsNone(no_first.middle)
        self.assertIsNone(no_first.final)
        self.assertIsNone(graph.withdraw(graph.final.source).final)
        self.assertIsNotNone(graph.final)
        replacement = graph.teach("middle","replacement",[(a,b,a*b) for a,b in lab.PAIRS])
        self.assertIsNone(replacement.final)
        with self.assertRaises(ValueError):
            graph.withdraw("missing")
        with self.assertRaises(ValueError):
            graph.teach("final",graph.middle.source,[(a,b,a*b) for a,b in lab.PAIRS])

    def test_ambiguous_world_never_reaches_predictor(self):
        graph, _ = lab.lessons("joint")
        signals = dict.fromkeys(graph.subjects, (1,0,0))
        result = graph.solve(signals,lab.calibrate("west",1),"west",self.fail)
        self.assertEqual(result, ((None,None,None),None,None))

    def test_all_compositions_and_missing_prerequisites(self):
        for name in lab.COURSES:
            graph, revised = lab.lessons(name)
            home = lab.calibrate("home",3)
            for bits in itertools.product((0,1),repeat=3):
                a,b,c = bits
                expected = (a+b+c)%2 if name=="sequence" else (a*b+c)%2
                signals = dict(zip(graph.subjects,lab.BASIS))
                def predict(s,x):
                    self.assertEqual(x, signals[s]+(1.,))
                    return bits[graph.subjects.index(s)]
                for course,answer in ((graph,expected),(revised,1-expected)):
                    self.assertEqual(course.solve(signals,home,"home",predict)[2],answer)
                for subject in graph.subjects:
                    subset = {s:v for s,v in signals.items() if s!=subject}
                    self.assertIsNone(graph.solve(subset,home,"home",predict)[2])

    def test_independent_rules_exact_on_exam(self):
        for name in lab.COURSES:
            graph, _ = lab.lessons(name)
            home = lab.calibrate("home",3)
            for signals,truth in lab.exam(name,101):
                self.assertEqual(graph.solve(signals,home,"home",verify),truth)

    def test_new_exams_are_separate_from_teaching_and_each_other(self):
        from trial_rates07 import SUBJECTS, TAUGHT, examples
        from trial_school10 import block
        seen = set()
        for seed in lab.SEEDS:
            for subject in SUBJECTS[:3]:
                seen.update(tuple(x) for x,_ in examples(subject,"pretrain",200,seed))
            for subject in TAUGHT:
                for n in range(24):
                    for role in ("teach","probe"):
                        seen.update(x for x,_ in block(seed,n,role,subject).rows)
        for seed in lab.SEEDS:
            for name in ("budget10-exam", "repair10-exam", "curriculum10-sequence", "curriculum10-joint"):
                for subject in (TAUGHT if name.startswith("curriculum") else SUBJECTS):
                    rows = {tuple(x) for x,_ in examples(subject,name,128,seed)}
                    self.assertEqual(len(rows),128)
                    self.assertTrue(rows.isdisjoint(seen))
                    seen.update(rows)
