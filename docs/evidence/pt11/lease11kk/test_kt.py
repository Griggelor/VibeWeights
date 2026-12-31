"""Falsification tests for the standalone one-outcome replay."""
from pathlib import Path
import runpy
from unittest import TestCase, main
from unittest.mock import patch

KT = runpy.run_path(str(Path(__file__).with_name('choice_kt.py')))
Advisor = KT['Advisor']


def row():
    return dict(picks=[1,0,2],own=8,effects=[[0,0] for _ in range(8)],mode='a')


class Channel(TestCase):
    def test_unobserved_rewards_do_not_change_next_feedback(self):
        rows = [row() for _ in range(12)]
        for lag in (0,2):
            for rep in range(32):
                actions,extra = KT['play'](rows,28300,rep,lag,'learned')
                self.assertEqual(extra,0)
                bad = [row() for _ in rows]
                for i,k in enumerate(actions):
                    bad[i]['effects'][1+(k==1)] = [8,0]
                self.assertEqual(KT['play'](bad,28300,rep,lag,'learned'),(actions,0))

    def test_reject_feedback_for_an_unchosen_arm(self):
        voter = Advisor('learned',1,0)
        k = voter.choose('a',[2,1,0])
        for bad in ({k:9,(k+1)%3:12},{k:17},{k:True},{}):
            with self.assertRaises(ValueError):
                voter.feedback(0,bad)
        voter.feedback(0,{k:12})
        with self.assertRaises(ValueError):
            voter.feedback(0,{k:12})

    def test_delay_order_and_late_drain(self):
        observed = []
        select, feedback = Advisor.choose, Advisor.feedback
        def choose(self,*args):
            observed.append(('choice',self.step))
            return select(self,*args)
        def learn(self,step,hits):
            observed.append(('result',step))
            return feedback(self,step,hits)
        with patch.object(Advisor,'choose',choose), patch.object(Advisor,'feedback',learn):
            KT['play']([row() for _ in range(4)],1,0,2,'learned')
        self.assertEqual(observed,[('choice',0),('choice',1),('choice',2),('result',0),
                                   ('choice',3),('result',1),('result',2),('result',3)])

    def test_old_version_has_no_credit(self):
        for variant in ('learned','carry','full'):
            voter = Advisor(variant,1,0)
            first = voter.choose('one',[2,1,0])
            voter.choose('two',[2,1,0])
            voter.feedback(0,{first:16} if variant!='full' else {0:16,1:16,2:16})
            self.assertEqual(any(voter.log),variant=='carry')

    def test_independent_of_version_names(self):
        rows = [row() for _ in range(12)]
        for r in rows[6:]:
            r['mode'] = 'Z'
        for r in rows:
            r['effects'][1] = [8,0]
        before = KT['play'](rows,20,7,2,'learned')
        for r in rows:
            r['mode'] = 'different' if r['mode']=='a' else 'new'
        self.assertEqual(before,KT['play'](rows,20,7,2,'learned'))

    def test_all_observations_are_billed_once(self):
        a,b = row(),row()
        b['picks'][0]=2
        for variant in KT['VARIANTS']:
            _,extra = KT['play']([a,b],1,0,2,variant)
            self.assertEqual(extra,48 if variant=='full' else 0)

    def test_duplicate_votes_share_credit(self):
        voter = Advisor('learned',1,0)
        self.assertEqual(voter.choose('id',[0,0,0]),0)
        voter.feedback(0,{0:16})
        self.assertEqual(voter.log,[1/16]*3)


if __name__ == '__main__':
    main()
