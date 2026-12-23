import unittest
try:
    import numpy as np
except ImportError:
    raise unittest.SkipTest('optional NumPy')
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from confirm11ap import rotate,shift,statistics,cross,Explorer,life,digest,fingerprint
from resume11ap import checkpoint,restore,Pupil


class Controls(unittest.TestCase):
    def test_disrupt_and_reallocate(self):
        rows = [dict(t=i,key=k,action=a) for i,(k,a) in enumerate(
            [('a','ask'),('a','ask'),('b','show'),('b','ask'),('','pass'),('b','ask')])]
        self.assertEqual(list(shift(rows)),[('a',0,1),('a',1,0),('b',3,5),('b',5,3)])
        new = rotate(rows,['a','b'])
        self.assertEqual([r['key'] for r in new],['a','b','b','a','','b'])
        self.assertEqual(rows[1]['key'],'a')

    def test_same_person_same_activity(self):
        log = [[a,p,t] for a in range(2) for p in (7,8) for t in (1,3)]
        y = np.repeat(np.array([100*a+10*p+t for a,p,t in log])[:,None],32,1)
        s = statistics(y,y,np.zeros(32),log)
        self.assertEqual(s['unpaired'],4.)
        self.assertEqual(s['mse'],0.)
        self.assertEqual(s['people'],{'7':0.,'8':0.})

    def test_carry_both_parts(self):
        rng = np.random.default_rng(413)
        data = [(rng.normal(size=(96,512)),np.arange(96)%6) for _ in range(3)]
        parent = Pupil(13,data)
        origin = fingerprint(parent)
        cache = (rng.normal(size=(120,5,32)),rng.normal(size=(120,2,5,32)))
        obj,seals = life(13,origin,cache)
        proof = dict(origin=origin,manifest='sources',seals=seals)
        payload = checkpoint(parent,obj,'sources')
        p,o = restore(payload,data,proof,1)
        self.assertEqual(p.save(),parent.save())
        self.assertEqual(obj.save(),o.save())
        with self.assertRaises(ValueError):
            restore(payload,data,proof,0)
        with self.assertRaises(ValueError):
            restore(payload,data,dict(proof,manifest='other'),1)

    def test_factorial_fork(self):
        rng = np.random.default_rng(49)
        cache = (rng.normal(size=(720,5,32)),rng.normal(size=(720,2,5,32)))
        arms = dict(cross(11,'source',cache))
        self.assertEqual(len(arms),4)
        kept = arms['kept_kept']
        for arm in arms.values():
            self.assertEqual(arm.rows[:360],kept.rows[:360])
        fresh = Explorer(11,'source')
        for _ in range(720):
            fresh.step(cache)
        self.assertEqual(digest(fresh.save()),digest(kept.save()))


    def test_choice_reconstruction_with_no_sensor_data(self):
        from choice11ap import reconstruct
        rng = np.random.default_rng(128)
        cache = (rng.normal(size=(120,5,32)),rng.normal(size=(120,2,5,32)))
        obj = Explorer(11,'a')
        for _ in range(120):
            obj.step(cache)
        self.assertEqual(reconstruct(11,obj.rows)['live']['asks'],sum(
            r['action']=='ask' for r in obj.rows))
        obj.rows[1]['action'] = 'edited'
        with self.assertRaises(ValueError):
            reconstruct(11,obj.rows)

    def test_hidden_control_is_same_initialization(self):
        from isolate11ap import frozen,Experts
        net = Experts(19)
        key = '2>12'
        x = np.ones((3,32))
        net.learn(key,x[0],np.ones(32))
        state = net.save()
        features = frozen(19,key,x,x,net)
        self.assertFalse(np.array_equal(features['adapted'][0],features['initial'][0]))
        self.assertEqual(net.save(),state)
