import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import audit_field_readout_decomposition as a
class ReadoutFixture(unittest.TestCase):
    def make(self):
        return dict(expected='field',preferred='field',record=[['entity','field','value']],likelihoods={'field':dict(tokens=[1,3],logprobs=[-.3,-.1],sum=-.4),'unknown':dict(tokens=[2,3],logprobs=[-2.,-.1],sum=-2.1)},output=dict(terminated=True,bounded=False,tokens=[4,3],text='Value!'))
    def test_outside_candidate(self):
        x=a.counts(self.make(),dict(field='field'));self.assertEqual(x['score_only'],1);self.assertEqual(x['score_only_outside_first_candidates'],1);self.assertEqual(x['free_error_record_value_text'],1)
    def test_candidate_first_not_global_claim(self):
        x=self.make();x['output']['tokens']=[2,3];q=a.counts(x,dict(field='field'));self.assertEqual(q['score_only_other_candidate_first'],1);self.assertEqual(q['score_only_outside_first_candidates'],0)
    def test_reject_inconsistent_receipt(self):
        x=self.make();x['preferred']='unknown'
        with self.assertRaises(RuntimeError):a.counts(x,dict(field='field'))
        x=self.make();x['likelihoods']['alias']=dict(tokens=[1,5,3],logprobs=[-.7,-.1,-.1],sum=-.9)
        with self.assertRaises(RuntimeError):a.counts(x,dict(field='field'))
if __name__=='__main__':unittest.main()
