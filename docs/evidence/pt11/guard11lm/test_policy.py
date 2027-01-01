"""Paired tests of the exact 4-D selector, disjoint allocation and inspection paths."""
from itertools import product
from pathlib import Path
import runpy
import sys
import unittest

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import check_policy as ref
import policy
import report


class AdmissionTests(unittest.TestCase):
    def test_all_possible_signatures(self):
        old = ref.training()
        data = policy.fit()
        for x in product(range(7),repeat=4):
            self.assertEqual(policy.select(data,x),ref.choose(old,x))

    def test_tied_schools_and_price(self):
        train = []
        for j in range(6):
            scores = np.zeros((5,2),dtype=int)
            scores[2] = [3,1] if j==5 else [0,0]
            train.append([((0,0,0,0),scores)]*3)
        choice = policy.select(train,(0,0,0,0))
        self.assertEqual(choice,dict(learn='both',safe='own',majority='evidence'))
        self.assertEqual(policy.select(train[::-1],(0,0,0,0)),choice)
        with self.assertRaises(ValueError):
            policy.select(train[:4],(0,0,0,0))

    def test_mixed_capacity_no_overlap_no_reuse(self):
        values = np.random.default_rng(42).integers(0,16,(20000,16))
        for i in range(0,26,2):
            values[26*400+i::26] = 0
        raw = ''.join(chr(65+i%26)+','+','.join(map(str,row))+'\n'
                      for i,row in enumerate(values)).encode()
        panels = list(policy.split(raw,36))
        self.assertEqual(len(panels),36)
        ids = {x.tobytes() for pair in panels for a in pair for x in a.reshape(-1,256)}
        self.assertEqual(len(ids),11664)
        for f,a,b in ref.schools(raw):
            np.testing.assert_array_equal(a,panels[f][0])
            np.testing.assert_array_equal(b,panels[f][1])
        with self.assertRaises(ValueError):
            list(policy.split(('A'+',1'*16+'\n').encode()*20000,36))

    def test_selection_does_not_depend_on_exams(self):
        raw = policy.fit()
        rng = np.random.default_rng(77)
        a,b = (rng.integers(1,32,(6,n,256)) for n in (44,10))
        def pick():
            result = policy.decide(29,a[:,10:16],a[:,:10],b,raw)
            return {k:(choice,[s.dump() for s in students.values()])
                    for k,(choice,students) in result.items()}
        before = pick()
        a[:,16:] = 0
        self.assertEqual(pick(),before)

    def test_unknown_data_rejected(self):
        with self.assertRaises(ValueError):
            policy.run(b'empty')

    def test_archive_detects_cross_group_and_stale_choice(self):
        import json
        doc = json.loads((HERE/'lv.json').read_bytes())
        report.audit(doc,'lv')
        key = doc['rows'][1]['choice']['learn']
        doc['rows'][1]['choice']['learn'] = 'own' if key!='own' else 'latest'
        with self.assertRaises(ValueError):
            report.audit(doc,'lv')
        doc['rows'][1]['choice']['learn'] = key
        doc['rows'][3]['f'] += 1
        with self.assertRaises(ValueError):
            report.audit(doc,'lv')


if __name__ == '__main__':
    unittest.main()
