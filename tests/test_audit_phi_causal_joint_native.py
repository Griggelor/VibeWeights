import sys,unittest,json
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audit_phi_causal_joint_native as a
class NativeCausalAuditFixture(unittest.TestCase):
    def test_exact_repair_and_corruption(self):
        h=np.ones((1,2,4),dtype=np.float32);d=np.array([[[.01,-.01,0,0],[.5,-.5,.5,-.5]]],dtype=np.float32)
        out,q,sc,sf=a.geometry.repair(h,d);r=a.repair_check(h,d,out,q,sc,sf.astype(np.int8))
        self.assertEqual(r['changed'],1)
        with self.assertRaises(RuntimeError):a.repair_check(h,d,out,q,np.ones_like(sc),sf.astype(np.int8))
    def test_plan_fail_closed(self):
        p=json.loads(a.PLAN.read_bytes());a.check_source();self.assertEqual(a.check_plan(p),p['scope']!='disabled')
        with self.assertRaises(RuntimeError):a.check_plan(dict(p,scope='final',shards=None))
    def test_exact_eos(self):
        g=dict(tokens=[1291,200020],terminated=True,blocked_reason=None)
        self.assertTrue(a.exact(g,[1291,200020]));self.assertFalse(a.exact(dict(g,terminated=False),[1291,200020]))
    def test_teacher_actual_boundary_and_ce(self):
        h=np.ones((1,2,3072),dtype=np.float32);d=np.zeros_like(h)
        H=np.zeros((1,2,64),dtype=np.float32);w=np.zeros((3072,64),dtype=np.float32)
        target=[1291,200020];logits=np.zeros((2,200064),dtype=np.float32)
        actual=logits.copy();actual[0,target[0]]=2.;actual[1,target[1]]=3.
        base=dict(native=h,delta=d,original=h,actual=h,source=h,logits=logits)
        arrays={'t.features':H,'t.projected':d,'t.unrepaired_delta':d,'t.delta':d,'t.realized':h,
                't.scale':np.ones((1,2),dtype=np.float64),'t.safe':np.ones((1,2),dtype=np.int8)}
        arrays.update({'t.actual.'+k:v for k,v in dict(base,logits=actual).items()})
        before=a.prior.ce(logits,target);after=a.prior.ce(actual,target)
        rec=dict(target=target,loss=after,baseline_loss=before,loss_delta=after-before,teacher_forced_top1=target,changed_rows=0,rows=2)
        A=a.Arrays(arrays);projection,repair=a.teacher(A,'t',base,H,w,target,rec)
        self.assertTrue(projection['physical_cap']);self.assertEqual(repair['changed'],0)
        self.assertEqual(A.used,set(arrays));self.assertLess(after,before)
        with self.assertRaises(RuntimeError):a.teacher(a.Arrays(arrays),'t',base,H,w,target,dict(rec,loss=before))
        corrupted=dict(arrays);corrupted['t.actual.actual']=h.copy();corrupted['t.actual.actual'][0,0,0]=2.
        with self.assertRaises(RuntimeError):a.teacher(a.Arrays(corrupted),'t',base,H,w,target,rec)
    def test_partial_and_final_scopes(self):
        p=json.loads(a.PLAN.read_bytes())
        pre=dict(a.ORIGINAL,run=a.EXECUTED_RUN,head=a.EXECUTED_HEAD,id=1,name='dev457-a-pre-cold')
        q=dict(p,scope='pre-cold',native=a.NATIVE,native_audit=a.NATIVE_AUDIT,qualification_plan_sha256=a.EXECUTED_PLAN_SHA,shards={'a':{'pre':pre}},aggregate=None)
        self.assertTrue(a.check_plan(q))
        with self.assertRaises(RuntimeError):a.check_plan(dict(q,qualification_plan_sha256='1'*64))
        with self.assertRaises(RuntimeError):a.check_plan(dict(q,scope='final'))
        with self.assertRaises(RuntimeError):a.check_plan(dict(q,shards={}))
        with self.assertRaises(RuntimeError):a.check_plan(dict(q,shards={'a':{'pre':dict(pre,head='0'*40)}}))
        with self.assertRaises(RuntimeError):a.check_plan(dict(q,shards={'a':{'pre':pre,'final':pre}}))
        with self.assertRaises(RuntimeError):a.check_plan(dict(q,aggregate=pre))
        with self.assertRaises(RuntimeError):a.check_plan(dict(q,native=dict(a.NATIVE,id=1)))
        with self.assertRaises(RuntimeError):a.check_plan(dict(q,shards={'a':{'pre':pre},'b':{'pre':dict(pre,name='dev457-b-pre-cold')}}))
if __name__=='__main__':unittest.main()
