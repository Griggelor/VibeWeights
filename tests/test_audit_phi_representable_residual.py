import sys
import unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audit_phi_representable_residual as a

class AuditFixture(unittest.TestCase):
    def test_native_lattice(self):
        x=np.array([0x3f80,0x3f80,0xbf80,0xbf80,0,0x8000,1,0x8001],dtype=np.uint16)
        d=np.array([1,-1,1,-1,1,-1,-1,1])
        self.assertEqual(a.next_bits(x,d,1).tolist(),[0x3f81,0x3f7f,0xbf7f,0xbf81,1,0x8001,0,0x8000])
        self.assertEqual(a.next_bits(x,d,2).tolist(),[0x3f82,0x3f7e,0xbf7e,0xbf82,2,0x8002,0x8001,1])
    def test_round_even_and_signed_zero(self):
        bits=np.array([0x3f808000,0x3f818000,0xbf808000,0x80000000],dtype=np.uint32)
        self.assertEqual(a.round_bf(bits.view(np.float32)).tolist(),[0x3f80,0x3f82,0xbf80,0x8000])
    def test_disabled_gate(self):
        p=dict(contract=a.CONTRACT,run=a.RUN,head=a.HEAD,enabled=False,index=None,model_reexecution=False,admission=False)
        self.assertFalse(a.gate(p));p['enabled']=True
        with self.assertRaises((RuntimeError,TypeError)):a.gate(p)
    def test_raw_parser(self):
        import json,struct,hashlib
        v=np.array([0x3f80,0xbf80],dtype='<u2').tobytes()
        h=json.dumps({'x':dict(dtype='BF16',shape=[2],data_offsets=[0,4])}).encode()
        raw=struct.pack('<Q',len(h))+h+v
        pin=hashlib.sha256(b'torch.bfloat16[2]'+v).hexdigest()
        self.assertEqual(a.parse(raw,{'x':('BF16',[2])},{'x':pin})['x'].tolist(),[0x3f80,0xbf80])
        with self.assertRaises(RuntimeError):a.parse(raw+b'x',{'x':('BF16',[2])},{'x':pin})
if __name__=='__main__':unittest.main()
