import sys
import unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audit_phi_label_contrast_alignment as m
class TestContrast(unittest.TestCase):
    def test_common_and_semantic_separated(self):
        c=np.array([[10.,0.],[0.,0.]])
        d=np.array([[0.,2.],[0.,0.]])
        labels=[0,1,0,1]
        grads=[[c+(1-2*t)*d,c-(1-2*t)*d] for t in labels]
        assignments={'a':labels,'b':[1-t for t in labels],'a-control':[1,0,0,1],'b-control':[0,1,1,0]}
        v=m.summarize(grads,assignments)
        self.assertAlmostEqual(v['geometry'][0]['common_energy_share'],100/104)
        self.assertAlmostEqual(v['worlds']['a']['means']['contrast_cosine'],1.)
        self.assertAlmostEqual(v['worlds']['b']['means']['contrast_cosine'],1.)
        self.assertAlmostEqual(v['worlds']['a']['means']['common_to_semantic_contrast'],0.)
        self.assertLess(v['worlds']['a-control']['means']['contrast_cosine'],1.)
if __name__=='__main__':unittest.main()
