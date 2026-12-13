import sys,unittest,copy,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import probe_phi_native_causal_joint_comparison as a
class NativeCausalFixture(unittest.TestCase):
    def test_gate(self):
        p,enabled=a.check();self.assertEqual(enabled,a.check_plan(p))
        with self.assertRaises(RuntimeError):a.check_plan(dict(p,qualified=True,native=None,audit=None))
        with self.assertRaises(RuntimeError):a.check_plan(dict(p,fraction=.25))
    def make(self):
        ids=[f'practice-{i}' for i in range(16)];target=[1291,200020];rows=[]
        for i,k in enumerate(ids):
            fit=i<4;g=dict(tokens=target,terminated=True,blocked_reason=None)
            rows.append(dict(row=k,scope='fit' if fit else ('new-template' if i<8 else 'new-practice-identity'),semantic_target=target,assigned_fit_target=target if fit else None,greedy=g,semantic_exact=True,assigned_fit_exact=True if fit else None,teacher=dict(loss_delta=-.25) if fit else None))
        return [dict(contract=a.CONTRACT,status='COMPLETED',arm=arm,source=dict(eos=[200020]),materials={},initial_state='x',fit_ids=ids[:4],readout_ids=ids,prompt_tokens={},targets={},qualification_plan_sha256='x',fraction=.125,iterations=20,all_transient_states_discarded=True,transient_fit_count=0,training_steps=0,retained_training_updates=0,held_model_read=False,validation_model_read=False,semantic_gain_pass=False,admission=False,modes=[dict(mode=m,rows=copy.deepcopy(rows),actual_teacher_loss_delta=-1.) for m in a.MODES]) for arm in a.ARMS]
    def test_matched_aggregate(self):
        r=self.make();out=a.summarize(r)
        self.assertEqual(out['aggregate-raw']['scopes']['new-practice-identity']['learned_pair'],8)
        self.assertEqual(out['original']['teacher_loss_delta']['a'],-1.)
        with self.assertRaises(RuntimeError):a.summarize(r[:3])
        r[0]['modes'][0]['rows'][0]['semantic_exact']=False
        with self.assertRaises(RuntimeError):a.summarize(r)
    def test_reject_loss_and_missing_mode(self):
        r=self.make();r[0]['modes'][0]['actual_teacher_loss_delta']=-2.
        with self.assertRaises(RuntimeError):a.summarize(r)
        r=self.make();r[1]['modes'].pop()
        with self.assertRaises(RuntimeError):a.summarize(r)
if __name__=='__main__':unittest.main()
