import unittest

import numpy as np
from rank11bm import study
from vibeweights.dictionary11bm import convert, Vocabulary
from vibeweights.rank11bm import Reader, WIDTH, competition, fit, pack, unpack


def synthetic(seed):
    rng = np.random.default_rng(seed)
    languages = ('de','en','fr','it')
    words = ['term'+a+b for a in 'abcdefghij' for b in 'abcdefghij'][:60]
    table = {k:rng.permutation(words) for k in languages}
    items = [{k:table[k][i] for k in languages} for i in range(60)]
    vectors = {k+row[k]:np.eye(60)[i] for i,row in enumerate(items)
               for k in languages if i<48 or k!='de'}
    keys = sorted(vectors)
    return convert(keys,np.stack([vectors[k] for k in keys])),items


class TransferTest(unittest.TestCase):
    def test_synthetic_new_permutation_and_missing_anchors(self):
        r = study(*synthetic(53),*synthetic(194))
        self.assertEqual(r['report']['inherited']['correct'],180)
        self.assertEqual(r['report']['raw']['correct'],144)
        self.assertLess(r['report']['scrambled']['correct'],100)
        self.assertFalse(r['passed'])  # A single threshold suffices on this example.
        self.assertTrue(r['restarted'] and r['revoked'])

    def test_revisions_and_bad_record(self):
        data,_ = synthetic(123)
        rule = pack(np.arange(WIDTH,dtype=float))
        with self.assertRaises(ValueError):
            unpack(rule[:-1])
        reader = Reader(Vocabulary(data),rule)
        key = next(iter(reader.rows))
        self.assertEqual(reader.read('itmissing')['action'],'unknown')
        reader.revise({key:None},0)
        saved = reader.weights.copy()
        for change,rev in (({key:None},0),({'invalid':None},1),({key:'invalid'},1)):
            with self.assertRaises(ValueError):
                reader.revise(change,rev)
            np.testing.assert_array_equal(saved,reader.weights)
        reader.revise({},1,forget=[key])
        np.testing.assert_array_equal(reader.weights,unpack(rule))

    def test_ties_and_fit_symmetry(self):
        np.testing.assert_array_equal(competition(np.array([[.5,.5,.25]])),[[0,0,-.25]])
        x = np.random.default_rng(42).standard_normal((12,4,WIDTH))
        y = np.arange(12)%4
        np.testing.assert_allclose(fit(x,y),fit(x[::-1,::-1],3-y[::-1]),atol=1.e-7)
        with self.assertRaises(ValueError):
            fit(x,y+5)
