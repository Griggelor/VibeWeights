import sys
import json
import unittest
from pathlib import Path
try:
    import numpy as np
except ImportError:
    raise unittest.SkipTest('optional NumPy')
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from vibeweights.depth11aq import Reflect,dream
from vibeweights.agency11aq import Depth
from vibeweights.experts11ap import Experts
from study11aq import train,batches,fresh,err,calibrate
from rewards11aq import school,one_trial
from continue11aq import sensor_cases
from vibeweights.self11am import Routes


class Recurrence(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(16)
        self.x = rng.normal(size=(64,32))
        self.y = np.tanh(.6*self.x)
        self.net = Reflect(15,32)

    def test_exact_expansion_and_isolation(self):
        old = Experts(233)
        old.learn('a',self.x[0],self.y[0])
        state = old.save()
        net = Reflect(233,32,state['experts']['a'])
        for d in (1,2,4,8,11):
            np.testing.assert_array_equal(net.paths(self.x,d)[:,-1],old.predict('a',self.x))
        net.learn(self.x,self.y,5)
        self.assertEqual(old.save(),state)
        self.assertNotEqual(net.p['gate'].shape,net.p['w'].shape)

    def test_shared_gate_backpropagation(self):
        n = self.net
        for _ in range(5):
            n.learn(self.x,self.y,4)
        analytic = n.gradients(self.x,self.y,4)
        for k,g in analytic.items():
            pos = np.unravel_index(abs(g).argmax(),g.shape)
            self.assertGreater(abs(g[pos]),1e-10)
            def value(delta):
                n.p[k][pos] += delta
                score = err(n.paths(self.x,4)[:,-1],self.y)
                n.p[k][pos] -= delta
                return score
            finite = (value(1e-5)-value(-1e-5))/2e-5
            self.assertAlmostEqual(g[pos],finite,places=8,msg=k)

    def test_steady_gate(self):
        self.net.gated = False
        for _ in range(4):
            self.net.learn(self.x,self.y,3)
        self.assertFalse(self.net.p['gate'].any())
        self.assertTrue(self.net.p['revise'].any())

    def test_more_depth_and_resume(self):
        before = err(self.net.paths(self.x,1)[:,0],self.y)
        model = train(self.net,self.x,self.y,batches(64,41,20))
        self.assertLess(err(model.paths(self.x,1)[:,0],self.y),before)
        restored = Reflect.load(json.loads(json.dumps(model.save())))
        for net in (model,restored):
            net.learn(self.x,self.y,6)
        self.assertEqual(model.save(),restored.save())
        with self.assertRaises(ValueError):
            model.paths(self.x,0)
        with self.assertRaises(ValueError):
            model.learn(self.x,self.y[:16],2)

    def test_stopping_compacts_rows(self):
        m = train(self.net,self.x,self.y,batches(64,17,8))
        class Policy:
            def more(self,prefix,budget):
                return np.arange(len(prefix))%2==0 if prefix.shape[1]<budget else np.zeros(len(prefix),bool)
        y,c = m.adaptive(self.x,4,Policy())
        self.assertEqual(c.sum(),64+32+16+8)
        np.testing.assert_allclose(y,m.paths(self.x,4)[np.arange(64),c-1],atol=1.e-12)
        d,_ = calibrate(m,self.x,self.y)
        np.testing.assert_array_equal(m.adaptive(self.x,4,d)[1],d.choose(m.paths(self.x,4)))

    def test_sleep_without_truth(self):
        m = train(self.net,self.x,self.y,batches(64,17,12))
        old = m.save()
        a,b = fresh(m),fresh(m)
        self.assertTrue(all(not v.any() for v in a.m.values()))
        dream(a,m,self.x,batches(64,14,9))
        dream(b,m,self.x,batches(64,14,9),'shuffled')
        self.assertEqual(m.save(),old)
        self.assertFalse(np.array_equal(a.p['revise'],b.p['revise']))
        with self.assertRaises(ValueError):
            dream(a,a,self.x,batches(64,14,1))

    def test_hidden_target_cannot_change_prefix(self):
        raw = np.random.default_rng(5).normal(size=(6,2,5,512))
        net = Routes('private',41)
        net.arrange(3)
        for key in ('0>03','012>12'):
            features = sensor_cases(net,key,{'train':(raw,[])})['train']
            corrupted = raw.copy()
            corrupted[:,int(key[-2]),int(key[-1])] *= -1
            alternative = sensor_cases(net,key,{'train':(corrupted,[])})['train']
            np.testing.assert_array_equal(features[0],alternative[0])
            self.assertFalse(np.array_equal(features[1],alternative[1]))

    def test_missed_trial_is_private(self):
        old = self.net.save()
        gains = one_trial(self.net,self.x,self.y,0,[1,2,3,4],np.arange(5,13))
        self.assertEqual(old,self.net.save())
        self.assertTrue(np.all(np.isfinite(gains)))

    def test_rankings_ignore_unbought_answers(self):
        x,y = np.tile(self.x,(4,1)),np.tile(self.y,(4,1))
        a,ids,p,t,b = school(self.net,x,y,17)
        y[ids] = np.nan
        c,other,q,u,d = school(self.net,x,y,17)
        self.assertEqual((a.save(),t,b),(c.save(),u,d))
        np.testing.assert_array_equal(ids,other)
        for k in p:
            np.testing.assert_array_equal(p[k],q[k])


    def test_checkpoint_roundtrip(self):
        from resume11aq import pack,restore,digest
        model = train(self.net,self.x,self.y,batches(64,29,8))
        controller,_ = calibrate(model,self.x,self.y)
        child = fresh(model)
        dream(child,model,self.x,batches(64,28,3))
        blob = pack(37,'sensor','a',dict(mixed=model,sleep=child),controller)
        proof = dict(seed=37,media='sensor',source='a',state=digest(model.save()),
                     student=digest(child.save()),controller=digest(controller.save()))
        restored,dreamed,choice = restore(blob,proof)
        for actual,original in zip((restored,dreamed,choice),(model,child,controller)):
            self.assertEqual(actual.save(),original.save())
        with self.assertRaises(ValueError):
            restore(blob,dict(proof,student=proof['state']))

    def test_partial_transfer_must_match_parent(self):
        import tempfile
        import hashlib
        from unittest.mock import patch
        from contextlib import chdir
        from types import SimpleNamespace
        import acquire11aq as source
        calls = []
        def transfer(command,check):
            calls.append(command)
            if len(calls)==1:
                Path('activities.zip.partial').write_bytes(b'old')
                return SimpleNamespace(returncode=18)
            self.assertIn('--continue-at',command)
            Path('activities.zip.partial').write_bytes(b'old_new')
            return SimpleNamespace(returncode=0)
        with tempfile.TemporaryDirectory() as root, chdir(root), \
                patch.object(source,'HASH',hashlib.sha256(b'old_new').hexdigest()), \
                patch.object(source.subprocess,'run',transfer),patch.object(source.time,'sleep'):
            source.fetch()
            source.fetch()
            self.assertEqual(len(calls),2)
            Path('activities.zip').write_bytes(b'wrong')
            with self.assertRaises(ValueError):
                source.fetch()
            self.assertEqual(Path('activities.zip').read_bytes(),b'wrong')
