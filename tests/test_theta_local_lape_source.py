from pathlib import Path
import sys
import unittest
from types import SimpleNamespace as NS
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_theta_local_lape_source as p


class ProducerTest(unittest.TestCase):
    def test_strict_revision_shard_inventory(self):
        names=p.MANDATORY|{f'model-{i:05d}-of-00004.safetensors' for i in range(1,5)}|{'unsafe.py','pytorch_model.bin'}
        ss=[NS(rfilename=n,size=10,blob_id='b'*40,lfs=NS(sha256='a'*64,size=10) if n.endswith('.safetensors') else None) for n in names]
        x=NS(id=p.REPO,sha=p.REVISION,card_data=NS(license='apache-2.0'),siblings=ss)
        self.assertEqual(len(p.inventory(x)),len(p.MANDATORY)+4)
        x.sha='a'*40
        with self.assertRaises(ValueError):p.inventory(x)

    def test_reference_gate_matched_vs_wrong(self):
        n=len(p.REFERENCES)
        m=[[.99 if i==j else .5 for j in range(n)] for i in range(n)]
        self.assertTrue(p.evaluate_similarity(m)['passed'])
        m[0][1]=.989
        self.assertFalse(p.evaluate_similarity(m)['passed'])
        m[0][1]=.5;m[0][0]=.97
        self.assertFalse(p.evaluate_similarity(m)['passed'])
        m[0][0]=float('nan')
        with self.assertRaises(ValueError):p.evaluate_similarity(m)

    def test_no_fuzzy_or_duplicate_reference_keys(self):
        self.assertEqual(len(p.REFERENCES),7)
        self.assertEqual(len(set(p.REFERENCES)),7)
        self.assertTrue(all(x.startswith('name: ') and ', shape: (' in x for x in p.REFERENCES))


if __name__=='__main__':unittest.main()
