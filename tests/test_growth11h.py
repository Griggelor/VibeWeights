"""Integration boundaries for variable private capacity and sealed restoration."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
try:
    from lesson_growth11h import course, material, restore, truth
    from trial_growth11h import one_setting, validate
    from trial_rates07 import initial
finally:
    sys.path.pop(0)


class GrowthTests(unittest.TestCase):
    def setUp(self):
        self.base = initial(312)
        self.base["heads"]["switch"] = [1.,0.,0.,0.,0.]

    def test_longer_budget_more_candidates_and_durable_restoration(self):
        old = deepcopy(self.base)
        rows,_ = material(312,set(),rounds=43)
        def run(**kwargs):
            return course(self.base,312,"room","forced",rows,
                          lambda n,o,x:truth("xor",n,o,x),radii=(.2,.35,.8,1.1),**kwargs)
        original = run()
        saved = json.loads(json.dumps(original["checkpoint"]))
        resumed = run(resume=saved)
        self.assertEqual(original["heads"],resumed["heads"])
        self.assertEqual(original["saved"][2],resumed["saved"][2])
        for o in ("a","b"):
            self.assertEqual(len(original["heads"][o][1]),43)
        self.assertEqual(self.base,old)

    def test_role_swap_and_silent_neuron_corruption_are_refused(self):
        rows,_ = material(312,set(),rounds=16)
        run = course(self.base,312,"room","forced",rows,lambda n,o,x:truth("linear",n,o,x))
        token = run["origin"]
        for mutation in ("weight","center","radius","role","missing"):
            saved = json.loads(json.dumps(run["saved"]))
            cells = saved[1]
            if mutation=="weight":
                cells["a"][0][2] += .001
            if mutation=="center":
                cells["a"][0][0][2] *= -1
            if mutation=="radius":
                cells["b"][1][1] *= 2
            if mutation=="role":
                cells["a"],cells["b"] = cells["b"],cells["a"]
            if mutation=="missing":
                del cells["b"]
            with self.subTest(mutation=mutation),self.assertRaises(ValueError):
                restore(self.base,token,16,saved)

    def test_open_lesson_and_control_boundary(self):
        original = deepcopy(self.base)
        row = one_setting(self.base,312,"xor",*material(312,set()),None)
        validate(row)
        self.assertEqual(self.base,original)
        limited = row["results"]["limited"]
        limited["widths"] = [5,3]
        with self.assertRaises(ValueError):
            validate(row)
