import string
import unittest

import numpy as np

from dictionary11bm import evaluate
from vibeweights.lexical11bm import compress,decompress,rank
from vibeweights.dictionary11bm import Vocabulary,Concepts,convert


class LanguageTransfer(unittest.TestCase):
    def test_projection_is_directional_and_typed(self):
        rows=np.array([[7.,0.,0.,-7.],[0,2,3,7],[0.,0.,0.,0.]])
        z=decompress(compress(rows))
        self.assertTrue(np.allclose(z[:2],rows[:2]/np.linalg.norm(rows[:2],axis=1,keepdims=True)))
        self.assertFalse(z[2].any())
        with self.assertRaises(ValueError):compress(np.ones((4,3)))
        with self.assertRaises(ValueError):decompress(np.array([[255]],dtype='u1'))
        self.assertEqual(rank(z[:2],z[:2]).argmax(1).tolist(),[0,1])

    def test_concepts_correction_corruption_and_revoke(self):
        raw=convert(['a','b','c','d'],np.array([[1.,0.],[0.,1.],[2.,.1],[.2,2.]]))
        model=Vocabulary(raw)
        s=Concepts(model,['a','b'])
        base=s.weights.copy()
        self.assertEqual(s.suggest('c')['candidate'],'a')
        self.assertEqual(s.suggest('missing')['action'],'unknown')
        s.teach('c',1,0)
        with self.assertRaises(ValueError):s.teach('c',None,0)
        with self.assertRaises(ValueError):s.teach('c',True,1)
        s.teach('c',0,1)
        self.assertTrue(np.array_equal(s.weights[1],base[1]))
        s.teach('c',None,2)
        self.assertTrue(np.array_equal(s.weights,base))
        with self.assertRaises(ValueError):Vocabulary(raw[:-1]+bytes([raw[-1]^1]))

    def test_isolated_words_and_pairs_positive_control(self):
        words=['wort'+a+b for a in string.ascii_lowercase for b in string.ascii_lowercase][:72]
        cases=[dict(zip(('de','en','it','fr'),words[i:i+4])) for i in range(0,72,4)]
        z=np.repeat(np.eye(16),4,axis=0)
        data=convert(words[:64],z)
        class Control:
            def vectors(self,ts):
                return Vocabulary(data).matrix(ts)
        d=evaluate(data,dict(zip(words,z)),cases[:16],cases[16:],Control())
        self.assertEqual(d['metrics']['student']['correct'],48)
        self.assertEqual(d['metrics']['student']['pairs']['correct'],168)
        self.assertLess(d['metrics']['permuted']['correct'],48)
        self.assertEqual(d['rejected'],6)

    def test_alignment_ignores_order_and_language_bias(self):
        from align11bm import adjust, encode
        class Codec:
            def encode(self,w):
                return [ord(w)-97]
        class Donor:
            def forward(self,rows,save):
                return {'final':np.eye(4)[np.array(rows)[:,0]]}
        keys,x,_=encode(Donor(),Codec(),{'de':['b','a'],'it':['d','c']})
        keys2,y,_=encode(Donor(),Codec(),{'it':['c','d'],'de':['a','b']})
        self.assertEqual(keys,keys2)
        np.testing.assert_array_equal(x,y)
        aligned=adjust(keys,x,'aligned')
        np.testing.assert_allclose(aligned,adjust(keys,x+np.repeat(
            [[1.,2.,3.,1.],[2.,-3.,1.,-2.]],2,axis=0),'aligned'))
        with self.assertRaises(ValueError):
            adjust(keys[::-1],x,'aligned')
