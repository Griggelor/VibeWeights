import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audit_phi_profile_learning as a

class IndependentProfileLearningAuditTest(unittest.TestCase):
    def test_gates_and_likelihood(self):
        rows=[]
        for r in a.task.cohort('held'):
            arms={k:dict(text=r['labels']['b' if k.startswith('b') else 'a'],terminated=True) for k in a.ALL}
            arms['zero']=dict(arms['base'])
            if r['kind']=='rule':
                arms['a-control']=dict(arms['b']);arms['b-control']=dict(arms['a'])
            rows.append(dict(**r,arms=arms))
        s=a.summary(rows)
        self.assertEqual((s['paired'],s['control_paired'],s['text_retained']),(16,0,4))
        self.assertTrue(a.gate(s))
        rows[0]['arms']['a']['terminated']=False
        self.assertEqual(a.summary(rows)['paired'],15)
        self.assertFalse(a.correct(dict(text='the answer is red',terminated=True),'red'))
        self.assertTrue(a.correct(dict(text=' RED. ',terminated=True),'red'))
    def test_zip_members(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'a.zip'
            with zipfile.ZipFile(p,'w') as z:z.writestr('report.json','{}')
            fs,m=a.unpack(p,('report.json',))
            self.assertEqual(fs['report.json'],b'{}')
            self.assertEqual(m['members']['report.json']['sha256'],a.sha(b'{}'))
            with self.assertRaises(RuntimeError):a.unpack(p,('cold.json',))
    def test_schedule(self):
        rows=a.schedule()
        self.assertEqual(len(rows),32)
        self.assertEqual(len({r['id'] for _,r in rows}),16)
        self.assertEqual([e for e,_ in rows],[0]*16+[1]*16)
    def test_active_manifest_copy(self):
        p=Path(__file__).resolve().parents[1]/'evidence/v08-dev392-audited-active-manifest.json'
        self.assertEqual(a.gitblob(p.read_bytes()),a.ACTIVE_MANIFEST_BLOB)
if __name__=='__main__':unittest.main()
