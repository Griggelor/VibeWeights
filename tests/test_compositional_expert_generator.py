import sys
import unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import compositional_expert_generator as m
class TestGenerator(unittest.TestCase):
    def test_description_order_and_refusal(self):
        np.testing.assert_array_equal(m.descriptor('expert: cobalt amber'),m.descriptor('expert: amber cobalt'))
        for x in ('expert: amber amber','expert: unknown','expert: ','python code','expert: amber  jade'):
            with self.assertRaises(ValueError):m.descriptor(x)
    def test_meta_fit_and_held_generation(self):
        train=[m.describe(x) for x in m.train_ids()]
        X=np.stack([m.features(x,True) for x in train])
        hidden=np.random.default_rng(42).normal(size=(21,64)).astype(np.float32)
        W=(X@hidden).reshape(-1,*m.SHAPE).astype(np.float32)
        decoder=m.fit(train,W,True);before=m.digest(decoder)
        held=m.describe(m.held_ids()[0])
        predicted=m.generate(held,decoder,True)
        np.testing.assert_allclose(predicted,(m.features(held,True)@hidden).reshape(m.SHAPE),atol=2e-6)
        self.assertEqual(m.digest(decoder),before)
        self.assertEqual(m.forward(predicted,np.eye(8,dtype=np.float32)).shape,(8,8))
    def test_unidentified_fit_rejected(self):
        with self.assertRaises(ValueError):m.fit(['expert: amber'],np.zeros((1,8,8),np.float32),True)
if __name__=='__main__':unittest.main()
