import sys,unittest,struct,json,hashlib
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audit_phi_saved_fit_functional as a
class AuditFixture(unittest.TestCase):
    def test_round_even_and_signed_zero(self):
        x=np.array([0x3f808000,0x3f818000,0x80000000],dtype=np.uint32).view(np.float32)
        self.assertEqual(a.round_bf(x).tolist(),[0x3f80,0x3f82,0x8000])
    def test_parser(self):
        v=np.array([0x3f80,0xbf80],dtype='<u2').tobytes()
        h=json.dumps({'x':dict(dtype='BF16',shape=[2],data_offsets=[0,4])}).encode()
        raw=struct.pack('<Q',len(h))+h+v;pin=hashlib.sha256(b'torch.bfloat16[2]'+v).hexdigest()
        self.assertEqual(a.parse(raw,{'x':pin})[0]['x'].tolist(),[0x3f80,0xbf80])
        with self.assertRaises(RuntimeError):a.parse(raw+b'x',{'x':pin})
    def test_sources(self):a.sources()
if __name__=='__main__':unittest.main()
