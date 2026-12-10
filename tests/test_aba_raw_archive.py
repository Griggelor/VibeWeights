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


    def test_transport_cold_and_member_binding(self):
        with tempfile.TemporaryDirectory() as t:
            d=Path(t);result={'rows':[{'parity':False}]}
            material={n:{'file_sha256':hashlib.sha256(n.encode()).hexdigest()} for n in ('zero','perturbed')}
            files={'report.json':json.dumps({'status':'COMPLETED','training_steps':0,
                'admission':False,'source_and_material_unchanged':True,
                'technical_transport_gate':False,'material':material,'result':result}),
                'cold.json':json.dumps({'cold_exact':True,'training_steps':0,'result':result}),
                'zero.safetensors':'zero','perturbed.safetensors':'perturbed'}
            p,pin=self.make(d,files);pin['transport_cold']=True
            pin['member_sha256']={k:hashlib.sha256(v.encode()).hexdigest() for k,v in files.items()}
            self.assertEqual(len(m.verify(p,pin)['members']),4)
            pin['member_sha256']['cold.json']='0'*64
            with self.assertRaises(ValueError):m.verify(p,pin)
            del pin['member_sha256']
            files['cold.json']=json.dumps({'cold_exact':True,'training_steps':0,'result':{}})
            p,pin=self.make(d,files);pin['transport_cold']=True
            with self.assertRaises(ValueError):m.verify(p,pin)
            files['cold.json']=json.dumps({'cold_exact':True,'training_steps':0,'result':result})
            files['zero.safetensors']='wrong'
            p,pin=self.make(d,files);pin['transport_cold']=True
            with self.assertRaises(ValueError):m.verify(p,pin)

    def test_readout_only_cold_exact_contract(self):
        with tempfile.TemporaryDirectory() as t:
            d=Path(t)
            r=dict(status='COMPLETED',training_steps=0,admission=False,frozen_material=True,
                   theta_executed=False,teacher_used_in_candidate_inference=False,bounded_gate=False)
            raw=json.dumps(r)
            c=dict(cold_exact=True,training_steps=0,actual=r,report_sha256=hashlib.sha256(raw.encode()).hexdigest())
            files={'report.json':raw,'cold.json':json.dumps(c)}
            p,pin=self.make(d,files);pin['readout_cold']=True
            self.assertEqual(len(m.verify(p,pin)['members']),2)
            pin['final_cold']=True
            with self.assertRaises(ValueError):m.verify(p,pin)
            for changed in (dict(c,actual={}),dict(c,report_sha256='0'*64),dict(c,training_steps=1)):
                p,pin=self.make(d,dict(files,**{'cold.json':json.dumps(changed)}))
                pin['readout_cold']=True
                with self.assertRaises(ValueError):m.verify(p,pin)
            p,pin=self.make(d,dict(files,**{'preheld.json':'{}'}));pin['readout_cold']=True
            with self.assertRaises(ValueError):m.verify(p,pin)


if __name__=='__main__':
    unittest.main()
