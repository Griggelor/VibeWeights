"""Negative controls for online eligibility and unseen revisions."""
import unittest
import numpy as np
from unittest.mock import patch
import confirm
import exam
import history
import study as s
import novelty
import fresh
from vibeweights import forage12 as f


class Protocol(unittest.TestCase):
    def test_bad_split(self):
        confirm.validate()
        bad = {k:list(rows) for k,rows in fresh.TEST.items()}
        bad['g'][0] = exam.SEED['p'][0]
        with patch.object(fresh,'TEST',bad),self.assertRaises(ValueError):
            confirm.validate()

    def test_leave_out_both_axes(self):
        past = history.history(s.source())
        w = history.fit(past,'p','phi')
        for k in past:
            if k[0]=='p' or k[1]=='phi':
                past[k] = None
        np.testing.assert_array_equal(w,history.fit(past,'p','phi'))
        del past['c','gemma',4]
        with self.assertRaises(ValueError):
            history.fit(past,'p','phi')

    def test_no_final_words_in_policy(self):
        hosts = s.source()
        a = novelty.freeze(hosts)
        with patch.object(exam,'TEST',None),patch.object(exam,'AUDIT',None):
            self.assertEqual(a,novelty.freeze(hosts))

    def test_first_offer_and_order(self):
        pool = s.POOLS['c']
        x = f.add({},exam.SEED['c'])
        def ask(word):
            return word
        self.assertEqual(history.probe(x,pool,ask),history.probe(x,pool[::-1],ask))

    def test_foreign_source_identity_has_no_weight(self):
        tutor = s.source()['phi']
        def train(name):
            return s.train({name:tutor},[name]*4,s.PRIMARY,'paired')[0]
        self.assertEqual(train('phi'),train('different name'))


if __name__=='__main__':
    unittest.main()
