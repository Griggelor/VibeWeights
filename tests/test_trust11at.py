import json
import unittest
import numpy as np
from life11as import DEST, digest
from vibeweights.trust11at import Memory, Risk, experiment, probes, choose
from vibeweights.repair11at import filter_change, moment, practice
from vibeweights.dream11as import Pool
from stream11at import run, routes_of
from study11as import PATHS
from movie11at import limit


class Repair(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(42)
        self.old = rng.normal(size=(8,5))
        self.new = rng.normal(size=(6,5))
        self.d = rng.normal(size=(5,12))

    def test_normal_equations(self):
        w = filter_change(self.d, self.new, self.old, 1.75)
        c = moment(self.new, 5)+np.eye(5)*.02
        g = moment(self.old, 5)
        np.testing.assert_allclose((c+1.75*g)@w, c@self.d, atol=1e-13)
        self.assertGreater(np.linalg.norm(c@g-g@c), .01)

    def test_scale_invariance_and_identity(self):
        x = filter_change(self.d, self.new, self.old)
        np.testing.assert_allclose(x, filter_change(self.d, 13*self.new, self.old/7))
        y = filter_change(self.d, self.new, self.old, 0)
        np.testing.assert_array_equal(y, self.d)
        self.assertFalse(np.shares_memory(y, self.d))

    def test_monotone_old_energy_on_rank_deficient_probes(self):
        a = [np.linalg.norm(self.old@filter_change(self.d,self.new[:1],self.old,m))
             for m in (0,.25,1,4,16)]
        self.assertTrue(np.all(np.diff(a)<0))

    def test_concentrated_interference(self):
        w = filter_change(np.eye(2), [[0,1]], [[1,0]])
        np.testing.assert_allclose(w, np.diag([1/21,1]))

    def test_reject_bad_calibration(self):
        for old in (self.old*0, self.old[:,:4], self.old*np.nan, []):
            with self.assertRaises(ValueError):
                filter_change(self.d,self.new,old)
        for mu in (-1, np.inf, np.nan):
            with self.assertRaises(ValueError):
                filter_change(self.d,self.new,self.old,mu)

    def test_replay_does_not_change_old_keys(self):
        source = np.eye(4)[np.random.default_rng(5).integers(4, size=(36,2,4))]
        p = Pool(5)
        p.expand(36)
        keys = p.latent[:24].copy()
        for mode in ('raw','slow','cycle','anchor','swap'):
            self.assertEqual(practice(p, source, 24, 3, mode), 288)
            np.testing.assert_array_equal(p.latent[:24], keys)
        with self.assertRaises(ValueError):
            practice(p, np.full_like(source,.25), 24, 1, 'raw')


class Trust(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.line = json.loads((DEST/'line16521.json').read_text())
        cls.archive = np.asarray(cls.line['state']['heads'])

    def test_paired_forks_and_restart(self):
        old = digest(self.line)
        r = Risk()
        run(16521,self.line,0,r,'random',ticks=40)
        a = run(16521,self.line,2,r,'learned',ticks=70)
        b = run(16521,self.line,2,Risk.load(r.save()),'learned',ticks=70,restart=False)
        self.assertEqual(a,b)
        self.assertEqual(a[0]['paired']['learned'][0],a[0]['post'])
        self.assertEqual(old,digest(self.line))

    def test_observation_budget(self):
        _,state,log = run(16521,self.line,1,Risk(),'age',ticks=50)
        self.assertEqual(sum(len(m['log']) for m in state['memory']),250)
        for action,_,_,_,*seen in log:
            self.assertNotEqual(seen[action//8],action%8)

    def test_private_copy(self):
        m = Memory(self.archive[0])
        m.observe(0,2)
        b = Memory.load(m.save())
        b.observe(0,1)
        self.assertEqual(m.head.w[0].argmax(),2)
        self.assertEqual(m.recent[0],2)
        self.assertEqual(len(m.experiences),1)

    def test_hidden_context_and_ambiguity(self):
        m = Memory(self.archive[0])
        for i in range(3):
            m.observe(i,(int(m.head.w[i].argmax())+1)%4)
        same = np.stack([m.head.w,m.head.w])
        m.observe(2, (int(m.head.w[2].argmax())+1)%4, same)
        self.assertEqual(m.switches,0)

    def test_no_future_features(self):
        z = Memory(self.archive[1]).features(self.archive)
        a = np.ones(8,bool)
        a[0] = False
        for rule in ('learned','uncertainty','age','conflict','random','prior'):
            self.assertNotEqual(choose(z,a,rule,np.zeros(12),-np.arange(8),np.zeros(10)),0)

    def test_routes_from_weights(self):
        self.assertEqual(tuple(routes_of(self.line)),PATHS)
        self.assertTrue(set(PATHS) < set(probes(routes_of(self.line))))

    def test_ambiguity_and_irrelevance(self):
        a = np.zeros((3,4),int)
        b = a.copy()
        b[2,2] = 3
        self.assertIsNone(experiment([a,b], 0, probes(PATHS), [((2,),2)]))
        self.assertIsNone(experiment([a,b], 2, probes(PATHS), [((0,),2)]))
        self.assertEqual(experiment([a,b], 2, probes(PATHS), [((2,),2)]),(2,))

    def test_budget_and_causality(self):
        a = np.ones(81)
        self.assertFalse(limit(a, 2).any())
        self.assertEqual(limit(a, 1).sum(), 20)
        a[18:] = 0
        np.testing.assert_array_equal(limit(a[:18],1),limit(a,1)[:18])

    def test_frozen_parent_and_new_heads(self):
        origin = self.archive.copy()
        m = Memory(origin[0])
        m.observe(1, (int(origin[0,1].argmax())+1)%4)
        np.testing.assert_array_equal(self.archive,origin)
        self.assertFalse(np.array_equal(origin[0],m.head.w))
