import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_readonly_gradient_preflight as p
class ReadOnlyGradientPreflight(unittest.TestCase):
    def test_fixed_balanced_practice(self):
        rows=p.selected()
        self.assertEqual([r['id'] for r in rows],list(p.IDS))
        self.assertEqual(len(rows),4)
        self.assertEqual(sum(r['labels']['a']=='red' for r in rows),2)
        self.assertTrue(all(r['id'].startswith('practice-') for r in rows))
if __name__=='__main__':unittest.main()
