import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_semantic_rule_baseline as p

class SemanticBaselineTest(unittest.TestCase):
    def test_fixed_cohort_and_rule(self):
        parts=p.preflight()
        self.assertEqual([len(x) for x in parts.values()],[16,16,20])
        for rows in parts.values():
            for r in rows:
                if r['kind']=='rule':
                    self.assertEqual(r['labels']['a'],'red' if r['semantic_class']=='animal' else 'blue')
                    self.assertNotEqual(r['labels']['a'],r['labels']['b'])
                    self.assertIn('animals get the label red',p.explicit(r,'a'))
                    self.assertIn('animals get the label blue',p.explicit(r,'b'))
        self.assertEqual(sum(r['labels']['a']!=r['controls']['a'] for r in parts['practice']),8)

if __name__=='__main__':unittest.main()
