"""Off-grid transfer and control for the learner's hypothesis class."""
from unittest import TestCase
from scripts import shift11hl as study


class ShiftTest(TestCase):
    def test_sparse_support_and_missing_features_are_neutral(self):
        space = study.t.Space(((1,0,0),(-1,0,0),(0,1,0),(0,-1,0)))
        self.assertEqual(space.estimate((),((0,0,-1),)).row,(0,0,0))
        positive = space.estimate((),((0,1,1),)).row
        self.assertEqual(positive[0],0)
        self.assertGreater(positive[1],0)
        self.assertEqual(positive[2],0)
        self.assertEqual(len(study.LARGE.directions),512+8*84)

    def test_two_directions_and_fresh_examination(self):
        for family in study.FAMILIES:
            rules = study.rules(24928,family,0)
            for w,v in rules.items():
                self.assertEqual(sum(bool(x) for x in v),3 if family=='sparse' else 9)
                self.assertTrue(all(abs(z)<=7 for z in v))
                if family=='sparse':
                    self.assertEqual(sum(v)%2,1)
        a,b = study.lab.Panel(),study.lab.Panel()
        study.trial(24928,'sparse',study.lab.coefficients(),a,b)
        self.assertEqual(len(a.jobs),1)
        self.assertEqual(len(b.jobs),2)
        self.assertTrue(set(a.jobs[0][1]).isdisjoint(b.jobs[0][1]))
        self.assertEqual(b.jobs[0][1],b.jobs[1][1])
        self.assertEqual(b.rows[0][4],[])
        self.assertEqual(len(b.rows[1][4]),2)
        with self.assertRaises(ValueError):
            study.run([24512])
