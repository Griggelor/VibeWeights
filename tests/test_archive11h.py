"""Reusing an earlier private state requires its full authenticated prefix."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
try:
    from lesson11h import material, truth
    from trial_archive11h import VERSION, course, restore, one_setting, validate
    from trial_rates07 import initial
finally:
    sys.path.pop(0)


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        self.base = initial(312)
        self.base["heads"]["switch"] = [1.,0.,0.,0.,0.]
        self.seed = 312
        self.rows,self.seen = material(self.seed,"return",set(),version=VERSION)

    def test_earlier_state_and_role_are_part_of_proof(self):
        run = course(self.base,312,"room","expand",self.rows,
                     lambda n,o,x:truth("return",n,o,x))
        restore(self.base,run["origin"],run["checkpoint"])
        for i in (0,5,16):
            saved = deepcopy(run["checkpoint"])
            saved[1][i]["a"][0][0] += .1
            with self.assertRaises(ValueError):
                restore(self.base,run["origin"],saved)

    def test_archives_are_private_and_reconstructible(self):
        old = deepcopy(self.base)
        row = one_setting(self.base,312,"return",self.rows,self.seen,None)
        self.assertEqual(self.base,old)
        validate(row)
        row["results"]["expand"]["use"]["a"][3] -= 1
        with self.assertRaises(ValueError):
            validate(row)
