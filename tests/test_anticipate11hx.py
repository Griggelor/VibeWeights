import unittest
from unittest.mock import patch

from scripts import anticipate11hx as study
from vibeweights.anticipate11hx import Router, decode, features, fit, shortcut


class ForecastTests(unittest.TestCase):
    def test_decoded_errors_do_not_depend_on_action_given_the_same_label(self):
        for votes in (0, 1, 257, 511):
            for target in (0,1):
                expected = tuple(int((votes>>j)&1 != target) for j in range(9))
                for bit in (0,1):
                    self.assertEqual(decode(votes + bit*512 + int(bit==target)*1024), expected)
        for bad in (False,-1,2048):
            with self.assertRaises(ValueError):
                decode(bad)

    def test_fit_does_not_peek_at_current_error(self):
        # One all-right vote makes all nine targets identical, x=(1,1,0,...).
        model = fit(((1024,),))
        self.assertEqual(model, ((385,385)+(0,)*22,)*9)
        self.assertEqual(features(()),(100,100)+(0,)*22)
        with self.assertRaises(ValueError):
            fit(())
        with self.assertRaises(ValueError):
            Router(model[:-1])

    def test_majority_is_strict_recent_and_independent_of_future(self):
        wrong = ((1,),-1)
        right = ((1,),1)
        self.assertEqual(shortcut((1,),(8,),(wrong,)*2+(right,)*2),(8,))
        self.assertEqual(shortcut((1,),(8,),(right,)*10+(wrong,)*3),(-8,))

    def test_different_development_artifact(self):
        with patch.object(study, 'REFERENCE', 'changed'):
            with self.assertRaises(ValueError):
                study.train()
        for seeds in ((25056,), (25152,25152), (25216,)):
            with self.assertRaises(ValueError):
                study.run(seeds)

    def test_shared_lessons_and_fresh_shift(self):
        lab = study.ht
        seed = 24930
        family = 'nonuniform'
        router = Router(((0,)*24,)*9)
        prepared = lab.prepare(seed,family)
        beta = lab.lab.coefficients()
        result = lab.simulate(seed,family,'novel',prepared,beta,router)[0]
        shadow = lab.simulate(seed,family,'novel',prepared,beta)[0]
        self.assertEqual(result[6][:-2],shadow[6])
        self.assertEqual(result[6][-1],shadow[6][9])
        initial = prepared[0][1]
        end,changed = lab.target(seed,family,'novel',initial)
        for w in changed:
            self.assertNotIn(end[w], (initial[w],tuple(-v for v in initial[w])))
