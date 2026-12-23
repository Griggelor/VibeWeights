import json
import unittest
try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    from vibeweights.lesson11am import SIZE,recipe,draft,practice
    from vibeweights.self11am import Routes,Ledger,ACTIONS,branch,choose
    from vibeweights.bridges11am import balanced,acquire,cases
    from material11am import SOURCE,TARGET,PEOPLE


@unittest.skipIf(np is None,'optional NumPy')
class Experiences(unittest.TestCase):
    def setUp(self):
        self.pupil = Routes('private',14)
        self.pupil.arrange(3)
        rng = np.random.default_rng(16)
        self.data = [(rng.normal(size=(48,512)),np.arange(48)%6) for _ in range(3)]

    def test_separation_and_balanced_questions(self):
        self.assertTrue(set(SOURCE).isdisjoint(TARGET))
        self.assertEqual(len(set(sum(PEOPLE,()))),8)
        labels = [y for x,y in self.data]
        _,_,train = cases(4,1,labels,False)
        _,truth,test = cases(4,1,labels,True)
        self.assertTrue(set(train).isdisjoint(test))
        for y in truth:
            self.assertEqual(y[balanced(y,1)].sum(),0)
        bought = []
        def answer(i):
            bought.append(i)
            return 1 if i%2 else -1
        x = np.eye(6)[np.arange(192)%6]
        _,ids = acquire(x,x[::-1],answer,'ordered','mix',44)
        self.assertEqual(ids,bought)
        self.assertEqual(len(set(ids)),128)

    def test_revocation_after_reload(self):
        book = Ledger(np.eye(3))
        report = book.save()
        book.observe(0,0,np.array([1.,.2,.9]))
        self.assertEqual(book.conflicts(0),[2])
        first = book.save()
        book.observe(1,0,np.array([1.,.5,.1]))
        restored = Ledger.load(book.save())
        self.assertAlmostEqual(restored.estimate(0)[2],.1)
        self.assertEqual(restored.conflicts(0),[1])
        restored.undo()
        self.assertEqual(restored.conflicts(0),[2])
        self.assertEqual(restored.save(),first)
        restored.undo()
        self.assertEqual(restored.conflicts(0),[])
        self.assertEqual(restored.save(),report)
        with self.assertRaises(ValueError):
            restored.undo()

    def test_unknown_routes_and_full_copy(self):
        for stage in (3,4):
            self.pupil.arrange(stage)
            p = self.pupil.overlap()
            self.assertTrue(np.all((p[np.triu_indices(3,1)]>0)&(p[np.triu_indices(3,1)]<1)))
            self.assertTrue(self.pupil.equal(Routes.load(self.pupil.save())))

    def test_cost_and_no_unrequested_labels(self):
        tasks = list(enumerate(self.data[:2]))
        start = Routes.load(self.pupil.save())
        for action in ACTIONS:
            calls = []
            def query(j):
                calls.append(j)
                return tuple(a[:2] for a in self.data[j])
            pupil,cost = branch(self.pupil,action,tasks,self.data,query,19)
            self.assertEqual(calls,[0,1] if action=='ask' else [])
            self.assertEqual(sum(cost[k] for k in ('answers','steps','probes')),0 if action=='skip' else 16)
            self.assertTrue(start.equal(self.pupil))
            self.assertEqual(pupil.equal(start),action=='skip')
        self.assertEqual(choose([-1,-2,-1,-3,0]),'skip')

    def test_recipe_replay_and_provenance(self):
        rng = np.random.default_rng(300)
        weights = rng.normal(size=SIZE)
        x,y = self.data[0]
        a,b,f = draft(self.pupil,0,(x,y),weights,rng,np.zeros(len(y)))
        self.assertTrue((y[a]==y[b]).all() and (a!=b).all())
        self.assertTrue(((f>0)&(f<.5)).all())
        clone = Routes.load(self.pupil.save())
        practice(clone,0,(x,y),weights,np.random.default_rng(5),3)
        restored = json.loads(json.dumps(weights.tolist()))
        practice(self.pupil,0,(x,y),restored,np.random.default_rng(5),3)
        self.assertTrue(clone.equal(self.pupil))
        for bad in ([0], [np.nan]*SIZE):
            with self.assertRaises(ValueError):
                recipe(bad)
