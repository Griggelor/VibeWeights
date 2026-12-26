import unittest

import numpy as np
from partial11bm import suppress, mix


class PartialPairs(unittest.TestCase):
    def test_strong_vote_discards_only_disagreement(self):
        image = np.eye(10,dtype=float)[:4]
        audio = image.copy()
        audio[[1,2],:] = [0.,0.,0.,.95,.05,0.,0.,0.,0.,0.]
        audio[2,3:5] = .94,.06
        kept, skipped = suppress(image,audio)
        self.assertEqual(skipped,1)
        np.testing.assert_array_equal(kept[[0,2,3]],image[[0,2,3]])
        np.testing.assert_array_equal(kept[1],np.full(10,.1))
        np.testing.assert_array_equal(image,np.eye(10)[:4])
        audio[0,0] = np.nan
        with self.assertRaises(ValueError):
            suppress(image,audio)

    def test_partial_dose_preserves_split_and_image_budget(self):
        grid = np.arange(300).reshape(10,30)
        idx = np.r_[grid[:,:20].ravel(),grid[:,20:].ravel()]
        clean = idx[:,None]
        changed = np.where(idx<60,(idx+30)%60,idx)[:,None]
        for k in (1,3,5):
            out = mix(clean,changed,idx,k)
            self.assertEqual(int((out!=clean).sum()),6*k)
            self.assertEqual(sorted(out[:,0]),list(range(300)))
        with self.assertRaises(AssertionError):
            mix(clean,np.roll(changed,1,axis=0),idx,1)
