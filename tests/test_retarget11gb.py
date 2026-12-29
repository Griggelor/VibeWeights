"""Metamorphic tests on paired, hidden changes of the role distribution."""
from unittest import TestCase
from unittest.mock import patch

from scripts import retarget11gb as lab
from vibeweights.reallocate11fy import Window
from vibeweights.retarget11gb import decide


class Paired(TestCase):
    def test_world_and_timing_equal_only_roles_change(self):
        for kind in lab.fr.KINDS:
            start,a = lab.fr.stream(672,0,kind)
            other,b = lab.fr.stream(672,0,kind,reverse_role=False)
            self.assertEqual(start,other)
            changes = []
            for t,(r,s) in enumerate(zip(a,b,strict=True)):
                for (w,x),(u,y) in zip(r,s,strict=True):
                    self.assertEqual((w,x[:-1]),(u,y[:-1]))
                    if x!=y:
                        changes.append(t)
            if start is None:
                self.assertEqual(changes,[])
            else:
                self.assertEqual(min(changes),start)

    def test_current_evidence_not_a_one_way_latch(self):
        window = Window((80,20))
        predicted,periods,plan = ('a',),('b',),('c',)
        class Model:
            def estimate(self,w):
                return (.5,.5)
        def pair():
            with patch('vibeweights.retarget11gb.finish',side_effect=[predicted,periods]):
                return decide((Model(),),window,(),(),(),0,plan)
        window.observe(0,(8,2))
        self.assertEqual(pair()['gated'],plan)
        window.observe(1,(0,3))
        self.assertEqual(pair()['gated'],predicted)
        self.assertEqual(pair()['simple'],periods)
        window.observe(2,(32,8))
        self.assertEqual(pair()['simple'],plan)

    def test_complete_replay_and_detected_cross_arm_change(self):
        data = lab.run([449])
        for series in data['starts'].values():
            only, = series
            self.assertEqual(only['arms']['list'][12],0)
            self.assertEqual({sum(r[:3]) for r in only['arms'].values()},{10240})
            self.assertEqual(len({r[7] for r in only['arms'].values()}),1)
            self.assertLessEqual(only['arms']['gated'][12],only['switches'])
        original = lab.decide
        def damaged(*args):
            result = original(*args)
            result['list'] = ()
            return result
        with patch.object(lab,'decide',damaged),self.assertRaisesRegex(ValueError,'altered reference'):
            lab.run([449])
