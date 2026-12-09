"""Offline archive verifier tests; no GitHub credentials or model needed."""
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

p=Path(__file__).resolve().parents[1]/'scripts'/'verify_aba_raw_archive.py'
spec=importlib.util.spec_from_file_location('verify_aba_raw_archive',p)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)


class ArchiveTests(unittest.TestCase):
    def make(self,d,files):
        p=d/'artifact-123.zip'
        with zipfile.ZipFile(p,'w') as z:
            for k,v in files.items():
                z.writestr(k,v)
        pin={'id':123,'name':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
        return p,pin

    def test_exact_and_manifest(self):
        with tempfile.TemporaryDirectory() as t:
            d=Path(t);p,pin=self.make(d,{'nested/report.json':'negative evidence'})
            pins={'contract':'aba-raw-evidence-archive-v1','draft':True,'target':'a'*40,
                  'groups':{'historical':{'tag':'test-archive','artifacts':[pin]}}}
            a=m.verify_group(pins,'historical',d)
            self.assertEqual(a,m.verify_group(pins,'historical',d))
            (d/'archive-manifest.json').write_text('{}')
            with self.assertRaises(ValueError):
                m.verify_group(pins,'historical',d)

    def test_hash_and_traversal(self):
        with tempfile.TemporaryDirectory() as t:
            d=Path(t);p,pin=self.make(d,{'../outside':'bad'})
            with self.assertRaises(ValueError):
                m.verify(p,pin)
            p,pin=self.make(d,{'report.json':'ok'})
            pin['sha256']='0'*64
            with self.assertRaises(ValueError):
                m.verify(p,pin)

    def test_negative_scientific_gate_preserved(self):
        with tempfile.TemporaryDirectory() as t:
            d=Path(t);pre=b'{}'
            p,pin=self.make(d,{'preheld.json':pre,'report.json':json.dumps(
                {'status':'COMPLETED','preheld_sha256':hashlib.sha256(pre).hexdigest(),
                 'bounded_gate':False}),'cold.json':json.dumps({'cold_exact':True,'training_steps':0})})
            pin['final_cold']=True
            self.assertEqual(len(m.verify(p,pin)['members']),3)


if __name__=='__main__':
    unittest.main()
