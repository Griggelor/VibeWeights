import inspect
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_profile_matched_learning as p

class ProfileLearningTest(unittest.TestCase):
    def test_manifest_guard(self):
        m=p.read(p.MANIFEST)
        m['qualified']=False;m['confirmation']['artifact_id']=None;m['confirmation']['report_sha256']=None
        self.assertFalse(p.gate(m))
        m['qualified']=True
        with self.assertRaises(RuntimeError):p.gate(m)
    def test_exact_scientific_core(self):
        for name in ('schedule','targets','checked_receipt','read_materials','score','likelihood_summary','train','evaluate'):
            old=inspect.getsource(getattr(p.historical,name))
            new=inspect.getsource(getattr(p,name))
            old=old.replace("load_candidate('phi',expected=b['source'])","load_candidate('phi',offline=True,expected=b['source'])").replace("load_candidate('phi',offline=cold,expected=b['source'])","load_candidate('phi',offline=True,expected=b['source'])")
            self.assertEqual(new,old,name)
        self.assertEqual(p.STEPS,32)
        self.assertEqual(len(p.METHODS)*len(p.ARMS)*p.STEPS,256)
if __name__=='__main__':unittest.main()
