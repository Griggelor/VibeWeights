import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_contrastive_baseline as p

class BaselineTest(unittest.TestCase):
    def test_fixed_cohorts_and_labels(self):
        parts=p.preflight()
        self.assertEqual([len(x) for x in parts.values()],[16,16,20])
        for rows in parts.values():
            for r in rows:
                if r['kind']=='rule':
                    self.assertEqual(r['labels']['a'],p.WORDS[int(r['pair'][0]>r['pair'][1])])
                    self.assertNotEqual(r['labels']['a'],r['labels']['b'])
                    self.assertIn('if the first integer is smaller',p.explicit(r,'a'))
        self.assertEqual(sum(r['labels']['a']!=r['controls']['a'] for r in parts['practice']),8)

    def test_target_equal_length(self):
        class Tokenizer:
            def encode(self,w,add_special_tokens=False):return [1] if w=='red' else [2]
            def decode(self,ids):return 'red' if list(ids)==[1] else 'blue'
        self.assertEqual(p.target_tokens(Tokenizer(),{'eos':[9]}),{'red':[1,9],'blue':[2,9]})
        class Wrong(Tokenizer):
            def encode(self,w,add_special_tokens=False):return [1] if w=='red' else [2,3]
        with self.assertRaises(RuntimeError):p.target_tokens(Wrong(),{'eos':[9]})

if __name__=='__main__':unittest.main()
