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

    def test_explicit_large_member_bounds(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'artifact-123.zip';raw=b'x'*4096
            with zipfile.ZipFile(p,'w',compression=zipfile.ZIP_DEFLATED) as z:
                z.writestr('raw.safetensors',raw)
            pin={'id':123,'name':p.name,'bytes':p.stat().st_size,
                 'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
                 'member_sha256':{'raw.safetensors':hashlib.sha256(raw).hexdigest()}}
            with patch.object(m,'LIMIT',1024),patch.object(m,'PINNED_MEMBER_LIMIT',8192):
                with self.assertRaises(ValueError):m.verify(p,pin)
                pin['member_bytes']={'raw.safetensors':len(raw)}
                self.assertEqual(m.verify(p,pin)['members']['raw.safetensors']['bytes'],len(raw))
                pin['member_bytes']['raw.safetensors']+=1
                with self.assertRaises(ValueError):m.verify(p,pin)
                pin['member_bytes']['raw.safetensors']=8193
                with self.assertRaises(ValueError):m.verify(p,pin)
                pin['member_bytes']['raw.safetensors']=len(raw)
                del pin['member_sha256']
                with self.assertRaises(ValueError):m.verify(p,pin)
                pin['member_sha256']={'raw.safetensors':'0'*64}
                with self.assertRaises(ValueError):m.verify(p,pin)
                del pin['bytes']
                with self.assertRaises(ValueError):m.verify(p,pin)

if __name__=='__main__':
    unittest.main()
