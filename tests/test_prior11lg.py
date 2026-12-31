"""Directional assimilation, detached replay, exact local reference and invalid states."""
from io import BytesIO
from unittest import TestCase

import numpy as np
from scripts import prior11lg as experiment
from vibeweights import prior11lg as lg


class Impulse(TestCase):
    def setUp(self):
        self.x = np.zeros((3,6,12),dtype='i8')
        for k in range(3):
            self.x[k,:,k] = 1024
        self.bank = np.eye(3,12,k=6,dtype='i8')*32768
        self.ids = np.array([0,-1,2])
        self.term = lg.impulse(self.x,self.bank,self.ids)

    def test_swapped_tracks_are_not_a_local_withdrawal(self):
        terms = np.stack((self.term*0,self.term),axis=1)
        packet,field,reader = lg.Student.start(self.x,terms).dump(),'signed',lg.Student.load
        with np.load(BytesIO(packet),allow_pickle=False) as data:
            fields = dict(data)
        self.assertFalse(np.array_equal(fields[field][:,0],fields[field][:,1]))
        fields[field] = fields[field][:,::-1]
        bad = BytesIO()
        np.savez(bad,**fields)
        with self.assertRaisesRegex(ValueError,'binding'):
            reader(bad.getvalue())

    def test_new_coordinates_need_no_local_occurrence(self):
        # For each observed coordinate the true local weight is 6/(7*1024).
        expected = np.zeros_like(self.term)
        expected[6,0] = expected[8,2] = 3*1024/7
        np.testing.assert_allclose(self.term,expected,rtol=1e-14)
        prior = np.stack((self.term*0,self.term),axis=1)
        student = lg.Student.start(self.x,prior)
        with np.load(BytesIO(student.dump()),allow_pickle=False) as doc:
            self.assertEqual(set(doc.files),{'meta','factor','signed'})
        self.bank[:] = 0
        self.term[:] = 0
        hard, selected = lg.Student.load(student.dump()).heads()
        self.assertEqual(hard[0,6],0)
        self.assertEqual(selected[0,6],14654)
        self.assertTrue(np.array_equal(selected[1],hard[1]))
        self.assertEqual(selected[1,6],0)
        self.assertEqual(selected[2,6],0)
        self.assertEqual(selected[2,8],14654)

    def test_no_observed_gain_abstains(self):
        known = np.eye(3,12,dtype='i8')*32768
        choices = lg.links(self.x,known)
        self.assertEqual(choices['early'].tolist(),[0,1,2])
        self.assertEqual(choices['selected'].tolist(),[-1,-1,-1])
        np.testing.assert_array_equal(lg.impulse(self.x,known,choices['selected']),0)

    def test_positive_effect_and_permutation(self):
        for k in range(3):
            self.bank[k,k] = 3000
            self.x[k,2:] = 0
            self.x[k,2:,6+k] = 1024
        terms = []
        for bank in (self.bank,self.bank[::-1]):
            accepted = lg.links(self.x,bank)['selected']
            self.assertGreaterEqual((accepted>=0).sum(),2)
            terms.append(lg.impulse(self.x,bank,accepted))
        np.testing.assert_array_equal(*terms)

    def test_broken_slots_and_nonfinite_state(self):
        for ids in (np.array([2,2,1]),np.array([0,2,3]),np.array([0,-2,1]),self.ids[:2]):
            with self.assertRaises(ValueError):
                lg.impulse(self.x,self.bank,ids)
        for bad in (self.term[:,None,:]*np.nan, self.term.astype('f4')[:,None,:]):
            with self.assertRaises(ValueError):
                lg.Student.start(self.x,bad)

    def test_repeated_reload_and_rank_saturation(self):
        rng = np.random.default_rng(77)
        x = rng.integers(0,100,(3,26,12),dtype='i8')
        terms = np.stack((self.term*0,self.term),axis=1)
        state = lg.Student.start(x[:,:6],terms)
        for n in range(6,27,2):
            state = lg.Student.load(state.dump())
            np.testing.assert_array_equal(state.heads(),experiment.dual(x[:,:n],terms))
            np.testing.assert_array_equal(state.heads()[0],experiment.kl.teach(x[:,:n]))
            if n<26:
                state = state.advance(x[:,n:n+2])
        with self.assertRaises(ValueError):
            state.advance(x[:2,:2])

    def test_withdrawal_cannot_keep_a_nonzero_prior(self):
        with self.assertRaises(ValueError):
            lg.Student.start(self.x,self.term[:,None,:])
        both = lg.Student.start(self.x,np.stack([self.term*0,self.term],axis=1))
        clean = both.withdraw()
        self.assertEqual(clean.signed.shape,(12,1,3))
        self.assertFalse(np.shares_memory(clean.signed,both.signed))
        np.testing.assert_array_equal(clean.heads()[0],experiment.kl.teach(self.x))

    def test_full_detached_trial(self):
        rng = np.random.default_rng(42)
        x = rng.integers(0,100,(16,46,2048),dtype='i2')
        _,local,_,banks = next(experiment.kl.prepare(x,28100))
        ledger = experiment.le.study.Ledger()
        experiment.evaluate(ledger,28100,local,banks,x[::2,36:])
        self.assertEqual(ledger.cost['checked'],176)
        self.assertEqual(ledger.cost['clean'],11)
        self.assertEqual(ledger.cost['restarts'],1)
        self.assertEqual(ledger.scores['later/all/selected']['n'],160)
