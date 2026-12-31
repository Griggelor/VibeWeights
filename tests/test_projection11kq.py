"""Hand-computed signed transfer, noise controls and architectural invariants."""
import unittest

import numpy as np
from vibeweights import projection11kq as kq


class Projection(unittest.TestCase):
    def setUp(self):
        # The donor sees 9 vs 1 on coordinate 2, repeated without noise.
        self.x = np.array([[[10,0,9,0],[11,0,9,0]],[[0,10,1,0],[0,11,1,0]]],dtype='i2')
        self.rows = np.array([[0,0,32768,0]],dtype='i4')

    def test_signed_contribution_to_two_classes(self):
        own = kq.learn(self.x,None)['project'][0]
        head, w = kq.learn(self.x,self.rows)['project']
        np.testing.assert_array_equal(w,[[23170],[-23170]])
        self.assertTrue((own != head).any(axis=1).all())
        for i,s in enumerate((1,-1)):
            total = own[i]+self.rows[0].astype(float)*s*23170/32768
            expected = np.rint(total*32768/np.sqrt(sum(total*total)))
            np.testing.assert_array_equal(head[i],expected)

    def test_one_only_and_weaker(self):
        result = kq.learn(self.x,self.rows,kq.MODES)
        np.testing.assert_array_equal(result['single'][1],[[23170],[0]])
        np.testing.assert_array_equal(result['weaker'][1],[[11585],[-11585]])
        np.testing.assert_array_equal(result['raw'][1],result['project'][1])

    def test_one_only_abstains_when_tied(self):
        x = np.concatenate((self.x,self.x[:1]))
        self.assertFalse(kq.learn(x,self.rows,['single'])['single'][1].any())

    def test_noise_and_null_contrast(self):
        self.x[:,:,2] = [[0,10],[4,4]]
        noisy = kq.learn(self.x,self.rows,kq.MODES)
        self.assertFalse(noisy['project'][1].any())
        self.assertTrue(noisy['raw'][1].any())
        self.x[:,:,2] = 4
        for _,w in kq.learn(self.x,self.rows,kq.MODES).values():
            self.assertFalse(w.any())

    def test_nonbinary_equal_means_do_not_manufacture_contrast(self):
        x = np.zeros((3,5,5),dtype=np.int64)
        for i in range(3):
            x[i,:,i] = 1
        x[:,0,-1] = 1
        rows = 32768*np.eye(5,dtype=np.int64)[-2:]
        for head,w in kq.learn(x,rows,kq.MODES).values():
            self.assertFalse(w.any())
            np.testing.assert_array_equal(head,kq.unit(kq.ridge(x)))

    def test_nonzero_noise_discount(self):
        # Means 8 and 2, signal 18, unbiased variance 2 in each, noise 1.
        self.x[:,:,2] = [[7,9],[1,3]]
        w = kq.learn(self.x,self.rows)['project'][1]
        self.assertEqual(int(w[0,0]),round(32768*17/18/2**0.5))

    def test_one_lesson_and_withdrawal(self):
        short = self.x[:,:1]
        own = kq.unit(kq.ridge(short))
        head,w = kq.learn(short,self.rows)['project']
        np.testing.assert_array_equal(head,own)
        self.assertFalse(w.any())
        before = self.x.copy()
        changed,_ = kq.learn(self.x,self.rows)['project']
        changed[:] = 0
        np.testing.assert_array_equal(kq.learn(self.x,None)['project'][0],kq.unit(kq.ridge(before)))
        np.testing.assert_array_equal(before,self.x)

    def test_copies_and_rectangular_order(self):
        own = kq.unit(kq.ridge(self.x))
        extra = np.array([[20000,0,-26000,0]],dtype='i4')
        unique = np.vstack([extra,self.rows])
        noisy = np.vstack([self.rows,extra,self.rows,own,np.zeros_like(extra)])
        for a,b in zip(kq.learn(self.x,unique)['project'],kq.learn(self.x,noisy)['project'],strict=True):
            np.testing.assert_array_equal(a,b)
        self.assertEqual(kq.learn(self.x,own)['project'][1].shape,(2,0))

    def test_class_permutation(self):
        a,b = kq.learn(self.x,self.rows)['project']
        c,d = kq.learn(self.x[::-1,::-1],self.rows)['project']
        np.testing.assert_array_equal(a,c[::-1])
        np.testing.assert_array_equal(b,d[::-1])

    def test_cancellation_and_untouched(self):
        h = np.array([[32768,0],[1,2]])
        r = kq._compile(h,h[:1],np.array([[-32768],[0]]))
        np.testing.assert_array_equal(r,h)

    def test_bad_layouts(self):
        for x in (self.x[0], self.x[:1], self.x*-1, self.x*0, self.x.astype(float)):
            with self.assertRaises(ValueError):
                kq.learn(x,self.rows)
        for bank in (self.rows[:,:3], self.rows*2, self.rows.astype('u4'), self.rows[:0]):
            with self.assertRaises(ValueError):
                kq.learn(self.x,bank)
        for modes in (['bad'],[],['raw','raw'],'raw'):
            with self.assertRaises(ValueError):
                kq.learn(self.x,self.rows,modes)
