import sys
import unittest
from pathlib import Path
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_theta3b_source_free_restoration as p


class SourceFreeTest(unittest.TestCase):
    def test_schema_template_values_only(self):
        import torch
        a,b=p.template(0.),p.template(.375)
        self.assertEqual(list(a),list(p.trained.SCHEMA))
        self.assertEqual(list(a),list(b))
        self.assertTrue(all(tuple(a[k].shape)==v and a[k].dtype==torch.float32 for k,v in p.trained.SCHEMA.items()))
        self.assertTrue(all(torch.count_nonzero(v)==0 for v in a.values()))
        self.assertTrue(all(torch.all(v==.375) for v in b.values()))
        with self.assertRaises(ValueError):p.template(1.)

    def test_bundle_rejects_source_or_extra_files(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            (root/'original.safetensors').write_bytes(b'forbidden')
            with self.assertRaises(ValueError):p.bundle(root)

    def test_prediction_digest(self):
        self.assertEqual(p.hash_json([0,1]),p.hash_json([0,1]))
        self.assertNotEqual(p.hash_json([0,1]),p.hash_json([1,0]))


if __name__=='__main__':unittest.main()
