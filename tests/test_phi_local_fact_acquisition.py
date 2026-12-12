"""Dev337 prospective contract tests, no model load or actual training."""
import sys
from pathlib import Path
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import probe_phi_local_fact_acquisition as p

class LocalFactAcquisitionContract(unittest.TestCase):
    def test_cohort(self):
        rows=p.preflight()
        self.assertEqual(len(rows['practice']),40)
        self.assertEqual(len(rows['validation']),42)
        self.assertEqual(len(rows['held']),64)
        self.assertEqual(p.EPOCHS*len(rows['practice'])*2,160)
        for r in rows['held']:
            self.assertEqual(r['labels']['a']!=r['labels']['b'],r['kind']=='known')

    def test_missing_receipt_fails_before_load(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            with self.assertRaisesRegex(RuntimeError,'receipt absent'):
                p.qualification(root/'missing.json',root,root)

    def test_gate_requires_paired_absolute_and_controls(self):
        rows=[]
        for r in p.cohort('held'):
            arms={}
            for arm in p.ARMS:
                word=r['labels'][arm[0]] if arm in ('a','b') else r['labels']['a'] if r['kind']=='text' else 'unknown'
                arms[arm]=dict(tokens=[1],text=word,terminated=True)
            rows.append(dict(**r,arms=arms))
        s=p.summarize(rows)
        self.assertEqual(s['paired'],24)
        self.assertTrue(p.qualified(s))
        for r in rows:
            r['arms']['b']=dict(r['arms']['a'])
        self.assertFalse(p.qualified(p.summarize(rows)))

    def test_shuffled_control_must_lose_and_unknown_not_optional(self):
        rows=[]
        for r in p.cohort('validation'):
            arms={}
            for arm in p.ARMS:
                word=r['labels'][arm[0]] if arm in ('a','b','a-shuffle','b-shuffle') else r['labels']['a'] if r['kind']=='text' else 'unknown'
                arms[arm]=dict(tokens=[1],text=word,terminated=True)
            rows.append(dict(**r,arms=arms))
        self.assertFalse(p.qualified(p.summarize(rows)))
        for r in rows:
            if r['kind'] in ('wrong','unknown'):
                r['arms']['b']['text']='linen'
        self.assertFalse(p.qualified(p.summarize(rows)))

if __name__=='__main__':unittest.main()
