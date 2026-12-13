import sys,unittest,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import recover_phi_field_binding as a

class FieldRecoveryFixture(unittest.TestCase):
    def test_exact_source_and_partitions(self):
        a.source_check()
        rows=a.original.cohort('held')
        self.assertEqual(len(rows),15);self.assertEqual(len({r['id'] for r in rows}),15)
    def test_fixed_modes_and_arms(self):
        r=a.original.cohort('held')[0];row=dict(r,modes={m:{k:{} for k in a.original.ARMS} for m in a.original.MODES})
        a.validate_rows('held',[row],[r])
        with self.assertRaises(RuntimeError):a.validate_rows('held',[dict(row,id='other')],[r])
        with self.assertRaises(RuntimeError):a.validate_rows('held',[dict(row,modes={'value':row['modes']['value']})],[r])
        with self.assertRaises(RuntimeError):a.validate_rows('held',[],[r])
    def test_preheld_hash_fail_closed(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'preheld.json';p.write_text('{}')
            with self.assertRaises(RuntimeError):a.bind_preheld(p)
if __name__=='__main__':unittest.main()
