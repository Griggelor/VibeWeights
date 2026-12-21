from collections import Counter
from dataclasses import asdict
from pathlib import Path
import sys
import tempfile
import unittest

from vibeweights.school10 import School, choose, digest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
try:
    import trial_remedy10 as lab
    from trial_rates07 import initial
    from trial_school10 import block
finally:
    sys.path.pop(0)


class RemedyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.options = dict(course="test", subjects=lab.TAUGHT, initial=initial(211),
                            strategy="remedy", seed=211, budget=176, limit=8)

    def commit(self, school, observe):
        n,stamp,_,_ = school.snapshot()
        p = lab.material(211,"tutor",n,stamp,"live")
        school.confirm(p, current_source=lambda:"live", authorized=digest(asdict(p)),
                       verify=lab.verify, step=lab.learn, probability=observe)

    def test_quartet_diagnosis_reopens_and_refreshes(self):
        calls = []
        for n in range(8):
            def probe(model,s,x):
                calls.append((s,x))
                y = lab.verify(s,x)
                lowest = "new" if n < 4 else "old_a"
                confidence = .01 if s == lowest else .5 if s == "old_b" else .99
                return confidence if y else 1-confidence
            with School(self.root/"course", **self.options) as school:
                self.commit(school,probe)
                events = school.history()
                if n%4 == 0:
                    p = lab.material(211,"tutor",n,"","live")
                    self.assertEqual(calls[-24:],[(b.subject,x) for b in p.probes for x,_ in b.rows])
        self.assertEqual(len(calls),48)
        self.assertEqual([e["selected"] for e in events],
                         ["new","new","old_b","new","old_a","old_a","old_b","old_a"])
        self.assertEqual(events[-1]["spent"],176)

    def test_budget_fails_before_diagnosis(self):
        with School(":memory:", **(self.options | dict(budget=39))) as school:
            with self.assertRaisesRegex(ValueError, "budget"):
                self.commit(school,self.fail)
            self.assertEqual(school.snapshot()[0],0)

    def test_damaged_anchor_stops_cached_decision(self):
        with School(":memory:", **self.options) as school:
            self.commit(school, lab.probability)
            self.commit(school, self.fail)
            previous = school.snapshot()
            with school.db:
                school.db.execute("UPDATE lessons10 SET payload='{}' WHERE n=1")
            with self.assertRaisesRegex(ValueError, "damaged diagnosis"):
                self.commit(school,self.fail)
            self.assertEqual(previous, school.snapshot())

    def test_no_diagnosis_on_invalid_probability(self):
        with School(":memory:", **self.options) as school:
            with self.assertRaises(ValueError):
                self.commit(school,lambda *_:float("nan"))
            self.assertEqual(school.history(),[])

    def test_follow_up_is_budget_matched(self):
        for arm,expected in (("old_only",[48,48,0]),("spaced",[36,36,24])):
            counts = Counter()
            for n in range(96):
                p = lab.material(211,"follow",n,"","live")
                state,subject,_,cost = choose([],p,arm,lambda m,s,r:m.append(s),self.fail,211)
                self.assertEqual(state,[subject]*8)
                self.assertEqual(cost,dict(updates=8,kept_updates=8,copies=1,forwards=0))
                counts[subject]+=1
            self.assertEqual([counts[s] for s in lab.TAUGHT],expected)

    def test_replay_does_not_duplicate_lessons(self):
        seed=211
        first = lab.train(self.root,seed,initial(seed),"remedy","base")
        second = lab.train(self.root,seed,initial(seed),"remedy","base")
        self.assertEqual(first,second)
        self.assertEqual(first[1]["units"],528)

    def test_disjoint_data_and_independent_labels(self):
        for seed in lab.SEEDS:
            training = set()
            for s in lab.SUBJECTS[:3]:
                training.update(tuple(x) for x,_ in lab.examples(s,"pretrain",200,seed))
            for s in lab.TAUGHT:
                for n in range(24):
                    for role in ("teach","probe"):
                        training.update(x for x,_ in block(seed,n,role,s).rows)
            for phase,count in (("tutor",24),("follow",96)):
                for n in range(count):
                    p = lab.material(seed,phase,n,"","t")
                    p.validate(lab.TAUGHT,lab.verify)
                    for b in p.menu+p.probes:
                        for x,y in b.rows:
                            self.assertNotIn(x,training)
                            training.add(x)
            for split in ("panel","fresh"):
                for course in lab.COURSES:
                    for s,rows in lab.exam(seed,split,course).items():
                        self.assertEqual(len(rows),256)
                        for x,y in rows:
                            self.assertNotIn(tuple(x),training)
                            training.add(tuple(x))
                            a,b,c,_=x
                            actual = int(10*a-16*b+20*c+1>0) if s=="omitted" else lab.verify(s,x)
                            self.assertEqual(actual,y)

    def test_transition_counts_lost_and_gained_separately(self):
        left = [(True,True,False),(False,True,False)]
        right = [(False,True,False),(True,True,True)]
        result = lab.transitions(left,right)
        self.assertEqual(result["together_lost"],1)
        self.assertEqual(result["together_gained"],1)
        self.assertEqual(result["omitted_gained"],1)
        self.assertEqual(result["final_lost"],0)
