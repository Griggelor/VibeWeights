"""Audit query counts and budget allocation independently of the exam."""
import unittest
import budget as b


class Recorder:
    def __init__(self):
        self.items = {}

    def __call__(self,x):
        if x in self.items:
            raise AssertionError('duplicate label')
        self.items[x] = int(x[0])
        return self.items[x]


class Allocation(unittest.TestCase):
    def group(self):
        points = [format(i*13%64,'06b') for i in range(32)]
        return [(b.z.Growth(points[:24],points[24:],[],b.s.ZERO),Recorder()) for _ in range(3)]

    def test_equal_budget_and_cap(self):
        for method,expected in [('uniform',[16,16,16]),('value',[28,12,8])]:
            group = self.group()
            # Reward additional effort on the already largest project.
            b.spend(group,method,[0,1]+[0]*7)
            self.assertEqual([len(oracle.items) for _,oracle in group],expected)
            for obj,oracle in group:
                self.assertEqual({x:y for _,x,y,_ in obj.history},oracle.items)

    def test_steers_on_features_without_hidden_labels(self):
        group = self.group()
        order = b.spend(group,'value',[0,-1]+[0]*7)
        self.assertEqual(order,[0,1,2,0,1,2])
        for obj,oracle in group:
            b.features(obj)
            self.assertEqual(len(oracle.items),16)
