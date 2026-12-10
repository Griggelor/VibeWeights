import sys
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_preconditioned_custom_lape as p

class PreconditionedCustomTest(unittest.TestCase):
    def test_exact_dependency_set(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            (root/'report.json').write_text('{}')
            with self.assertRaises(ValueError):p.dependency(root)
        self.assertEqual(len(p.PINS),8)
        self.assertEqual(p.PINS['reference-vectors.safetensors'],p.PINS['cold-reference-vectors.safetensors'])
        self.assertEqual(p.PINS['warmup-vectors.safetensors'],p.PINS['cold-warmup-vectors.safetensors'])

    def test_schema_binding(self):
        self.assertEqual(set(p.ORDER),set(p.SCHEMA))
        with patch.object(p.discovery,'adapter_schema',return_value=p.SCHEMA):
            c=p.adapter_contract(Path('.'),set())
            self.assertEqual(c['covered'],0)
            self.assertEqual(c['total'],7)

if __name__=='__main__':unittest.main()
