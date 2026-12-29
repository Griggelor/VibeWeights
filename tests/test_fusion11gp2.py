from dataclasses import replace
from unittest import TestCase
from unittest.mock import patch

from scripts import fusion11gp2 as lab
from vibeweights import fusion11gp2 as blend


class SharedRule(TestCase):
    def test_return_is_the_signed_target_of_the_executed_choice(self):
        for a in range(2):
            for target in range(2):
                use = blend.Use((1,)*10,a)
                self.assertEqual(use.observe(a==target)[1],1-2*target)
            with self.assertRaises(ValueError):
                use.observe(1)

    def test_exhausted_iterator_cannot_bypass_validation(self):
        for x,y in [((1,)*10,True),((True,)*10,1),((1,)*9,1),((1,)*10,0)]:
            with self.assertRaises(ValueError):
                blend.fit(iter([(x,y)]))
        batch = [((1,)*10,1),((0,)*10,-1)]
        self.assertEqual(blend.fit(batch),blend.fit(iter(batch)))

    def test_coordinate_permutation_and_source_permutation(self):
        samples = ((7,-5,1),(3,-1,-5))
        v = (0,4,-3)
        rows = blend.basis(v,4,samples)
        self.assertEqual(rows,blend.basis(v,4,samples[::-1]))
        self.assertEqual(rows[::-1],blend.basis(v[::-1],4,tuple(x[::-1] for x in samples)))
        self.assertEqual(rows,blend.basis(tuple(9*x for x in v),4,samples))
        with self.assertRaises(ValueError):
            blend.basis(v,True,samples)

    def test_all_removals_recover_raw_local_coefficients(self):
        data = lab.gp.materials(24000)
        packets = lab.gp.market(24000,'shared',data)[0]
        stages,base,own = lab.paid(data,packets)
        self.assertEqual(stages[0].costs,(0,2,8,0))
        state = stages[-1]
        weights = (200,)*10
        self.assertEqual(len(lab.removed(state,base,own,weights)),8)
        for key in packets:
            state = state.withdraw(*key)
        self.assertEqual(blend.combine(state,weights).weights,state.local.weights)
        with self.assertRaises(ValueError):
            blend.combine(replace(state,mode='gh'),weights)

    def test_end_to_end_and_hard_replay_failure(self):
        result = lab.run([24000],[24128])
        self.assertEqual(result['uses'],96)
        self.assertNotEqual(result['weights'],result['rotated'])
        self.assertTrue(all(sum(r[2])==10 for r in result['rows']))
        with patch.object(lab.gp.lab,'restart',return_value=([],'')):
            with self.assertRaises(ArithmeticError):
                lab.run([24000],[24128])
