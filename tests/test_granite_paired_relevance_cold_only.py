import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_granite_paired_relevance_cold_only as p


class FrozenColdTest(unittest.TestCase):
    def test_exact_core_without_optional_import(self):
        with patch.object(p,'load_core',side_effect=AssertionError('unexpected model import')):
            p.check_core()
            with tempfile.TemporaryDirectory() as d:
                with self.assertRaisesRegex(RuntimeError,'exact frozen original members'):
                    p.verify(Path(d))

    def test_exact_member_set_required_before_import(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)
            names=('report.json','preheld.json','world-a.safetensors','world-b.safetensors',
                   'new-a.safetensors','new-b.safetensors','domain.safetensors','renderer.safetensors',
                   'warm.safetensors','fresh.safetensors')
            for n in names:
                (folder/n).touch()
            with patch.object(p,'load_core',side_effect=RuntimeError('model boundary reached')) as load:
                with self.assertRaisesRegex(RuntimeError,'model boundary reached'):
                    p.verify(folder)
                load.assert_called_once()
            (folder/'unexpected.json').touch()
            with patch.object(p,'load_core',side_effect=AssertionError('unexpected model import')):
                with self.assertRaisesRegex(RuntimeError,'exact frozen original members'):
                    p.verify(folder)
