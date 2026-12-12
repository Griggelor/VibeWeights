import sys,unittest,struct,json,hashlib
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audit_phi_output_reachability as a

class ReachabilityAuditFixture(unittest.TestCase):
    def test_ridge(self):
        h=np.eye(3,dtype=np.float32);g=np.array([[1.,-2.],[0.,3.],[-1.,4.]],dtype=np.float32)
        w,r=a.solve_ridge(h,g)
        self.assertAlmostEqual(r,.001)
        np.testing.assert_allclose(h@w.T,g/1.001,rtol=1e-6,atol=1e-6)
        with self.assertRaises(RuntimeError):a.solve_ridge(np.zeros_like(h),g)
    def test_capped_projection(self):
        h=np.ones((1,1,2),dtype=np.float64);f=np.ones((1,1,1),dtype=np.float32);w=np.array([[1.],[1.]],dtype=np.float32)
        expected=np.full((1,1,2),.125,dtype=np.float32)
        np.testing.assert_array_equal(a.fp32_projection(f,w,h),expected)
        self.assertEqual(a.projection_check(expected,f,w,h),0.)
    def test_raw(self):
        v=np.array([0x3f80,0xbf80],dtype='<u2').tobytes()
        h=json.dumps({'x':dict(dtype='BF16',shape=[2],data_offsets=[0,4])}).encode()
        raw=struct.pack('<Q',len(h))+h+v
        pin=hashlib.sha256(b'torch.bfloat16[2]'+v).hexdigest()
        self.assertEqual(a.read_arrays(raw,{'x':('BF16',[2])},{'x':pin})['x'].tolist(),[0x3f80,0xbf80])
        with self.assertRaises(RuntimeError):a.read_arrays(raw+b'x',{'x':('BF16',[2])},{'x':pin})
    def test_disabled_gate(self):
        p=dict(contract=a.CONTRACT,run=a.RUN,head=a.HEAD,enabled=False,index=None,model_reexecution=False,admission=False)
        self.assertFalse(a.gate(p));p['enabled']=True
        with self.assertRaises(RuntimeError):a.gate(p)
if __name__=='__main__':unittest.main()
