import sys
import unittest
from pathlib import Path
from types import SimpleNamespace as NS
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_theta3b_source_qualification as p


class SourceTest(unittest.TestCase):
    def test_inventory(self):
        names=p.small.MANDATORY|{'model/model.safetensors','unsafe.py','pytorch_model.bin'}
        ss=[NS(rfilename=n,size=10,blob_id='b'*40,lfs=NS(sha256='a'*64,size=10) if n.endswith('.safetensors') else None) for n in names]
        i=NS(id=p.REPO,sha='c'*40,card_data=NS(license='mit'),siblings=ss)
        self.assertEqual(set(p.inventory(i)),p.small.MANDATORY|{'model/model.safetensors'})
        i.id=p.small.REPO
        with self.assertRaises(ValueError):p.inventory(i)

    def test_bundle_requires_exact_matrix(self):
        f={'preprocessing/lape.safetensors':{'sha256':'0'*64}}
        m={'preprocessing/lape_config.json':p.small.PINNED_LAPE_CONFIG,'preprocessing/lape_index.json':p.small.PINNED_INDEX}
        self.assertEqual(p.bundle_identity(f,m),dict(config_same=True,index_same=True,matrix_same=False))


if __name__=='__main__':unittest.main()
