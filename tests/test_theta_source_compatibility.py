import hashlib
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as NS
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_theta_source_compatibility as p


class ThetaSourceTest(unittest.TestCase):
    def test_exact_lape_keys_no_fuzzy(self):
        r=p.coverage({'x.weight':(3,4),'x.bias':(3,)},
            {'name: x.weight, shape: (3, 4)','name: x.bias, shape: (4,)'})
        self.assertEqual(r['covered'],1)
        self.assertFalse(r['complete'])
        self.assertEqual(p.layer_name('x.bias',(3,)),'name: x.bias, shape: (3,)')

    def test_index_no_duplicates(self):
        with self.assertRaises(ValueError):p.index_rows(['x','x'])

    def test_inventory_safe_allowlist(self):
        files=[]
        for name in p.MANDATORY|{'model/model.safetensors','custom.py','pytorch_model.bin'}:
            lfs=NS(sha256='a'*64,size=10) if name.endswith('.safetensors') else None
            files.append(NS(rfilename=name,size=10,lfs=lfs,blob_id='b'*40))
        info=NS(id=p.REPO,sha='c'*40,card_data=NS(license='mit'),siblings=files)
        r=p.inventory(info)
        self.assertEqual(set(r),p.MANDATORY|{'model/model.safetensors'})
        self.assertEqual(r['model/model.safetensors']['sha256'],'a'*64)
        info.card_data.license='unknown'
        with self.assertRaises(ValueError):p.inventory(info)

    def test_verified_blob(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'data';f.write_bytes(b'abc')
            blob=hashlib.sha1(b'blob 3\0abc').hexdigest()
            self.assertEqual(p.verify_file(f,{'bytes':3,'git_blob_sha1':blob}),hashlib.sha256(b'abc').hexdigest())
            with self.assertRaises(ValueError):p.verify_file(f,{'bytes':3,'sha256':'0'*64})


if __name__=='__main__':unittest.main()
