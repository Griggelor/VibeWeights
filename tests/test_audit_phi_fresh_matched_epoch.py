import copy
import hashlib
import json
import struct
import sys
import unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audit_phi_fresh_matched_epoch as p


class AuditTest(unittest.TestCase):
    def test_schedule_and_inversion(self):
        rows=p.schedule()
        self.assertEqual(len(set(x[0] for x in rows)),16)
        for arm in p.ARMS:
            self.assertEqual(sum(p.target(i,arm)[0]=='red' for _,i in rows),8)
        self.assertEqual(sum(p.target(i,'a')!=p.target(i,'a-control') for _,i in rows),8)
        self.assertTrue(all(p.target(i,'a')==p.target(i,'b')[::-1] for _,i in rows))

    def test_raw_tensor_integrity(self):
        def raw(values,offsets=None):
            data=np.array(values,dtype='<f4').tobytes()
            header=json.dumps({'a':{'dtype':'F32','shape':[2],'data_offsets':offsets or [0,8]}}).encode()
            return struct.pack('<Q',len(header))+header+data
        data=np.array([1.,2.],dtype='<f4').tobytes()
        t=hashlib.sha256(b'torch.float32[2]'+data).hexdigest()
        expected=hashlib.sha256(b'a\0'+t.encode()+b'\0').hexdigest()
        self.assertEqual(p.state_hash(raw([1,2]),{'a':[2]}),expected)
        for b in (raw([1,np.nan]),raw([1,2],[1,8]),raw([1,2])+b'X'):
            with self.assertRaises(RuntimeError):
                p.state_hash(b,{'a':[2]})

    def test_index_fails_closed(self):
        index=dict(run_id=p.RUN,head_sha=p.HEAD,conclusion='success',
                   artifacts=[dict(id=i+1,name=f'fresh-{m}-{a}-{s}',expired=False,digest='sha256:'+'a'*64)
                   for i,(m,a,s) in enumerate((m,a,s) for m in p.METHODS for a in p.ARMS for s in p.SEGMENTS)])
        self.assertEqual(len(p.check_index(index)),16)
        for key,value in (('head_sha','0'*40),('conclusion','cancelled'),('artifacts',index['artifacts'][:-1])):
            bad=copy.deepcopy(index);bad[key]=value
            with self.assertRaises(RuntimeError):
                p.check_index(bad)

    def test_matched_prefix_and_bitwise_metrics(self):
        self.assertEqual(p.same_target_prefix('a','b-control'),4)
        self.assertEqual(p.same_target_prefix('b','a-control'),4)
        with self.assertRaises(RuntimeError):
            p.same_target_prefix('a','a-control')
        a=np.array([0.,1.,2.],dtype=np.float32)
        b=np.array([-0.,1.,3.],dtype=np.float32)
        self.assertEqual(p.compare_array(a,a),dict(elements=3,differing=0,max_abs=0.))
        self.assertEqual(p.compare_array(a,b),dict(elements=3,differing=2,max_abs=1.))
        with self.assertRaises(RuntimeError):
            p.compare_array(a,b.astype('f8'))
