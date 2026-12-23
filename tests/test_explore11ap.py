import unittest
import json
try:
    import numpy as np
except ImportError:
    raise unittest.SkipTest('optional NumPy')
from vibeweights.explore11ap import (Explorer, parse, query, answer, counts, propose,
                                     replay, senses)
from vibeweights.self11am import Routes


class Exploration(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(551)
        self.cache = (rng.normal(size=(144,5,32)),np.tanh(rng.normal(size=(144,2,5,32))))

    def test_mask(self):
        rng = np.random.default_rng(92)
        for _ in range(500):
            key = propose(rng)
            sources,lag,target = parse(key)
            self.assertTrue(lag or target not in sources)
            self.assertEqual(query(self.cache[0],key).shape,(144,32*len(sources)))
            self.assertEqual(answer(self.cache[1],key).shape,(144,32))
        for bad in ('1>01','12>02','00>12','0>21','6>00'):
            with self.assertRaises(ValueError):
                parse(bad)

    def test_show_and_pass_do_not_receive_answers(self):
        obj = Explorer(37,'source')
        x,y = self.cache
        for t in range(144):
            before = obj.experts.save()
            action,key = obj.choose(t)
            if action!='ask':
                y[t] = np.nan
            r = obj.step(self.cache)
            self.assertEqual((r['action'],r['key']),(action,key))
            if action!='ask':
                self.assertEqual(before,obj.experts.save())
                self.assertNotIn('observed',r)
        self.assertEqual(set(r['action'] for r in obj.rows),{'ask','pass','show'})
        self.assertEqual(sum(v[1] for v in counts(obj.rows).values()),sum(map(len,obj.open.values())))

    def test_rebuild_and_replay(self):
        obj = Explorer(112,'origin')
        for _ in range(90):
            obj.step(self.cache)
        data = json.loads(json.dumps(obj.save(),sort_keys=True))
        restored = Explorer.load(data,'origin')
        with self.assertRaises(ValueError):
            Explorer.load(data,'another')
        for _ in range(54):
            self.assertEqual(restored.step(self.cache),obj.step(self.cache))
        self.assertEqual(restored.save(),obj.save())
        self.assertEqual(replay(112,self.cache,obj.rows).save(),obj.experts.save())
        self.assertNotEqual(data,obj.save())

    def test_withdraw_both_frames(self):
        one,two = Explorer(55,'A'),Explorer(55,'A')
        poisoned = tuple(v.copy() for v in self.cache)
        for x in poisoned:
            x[12] = np.nan
        for t in range(100):
            one.step(self.cache,t==12)
            two.step(poisoned,t==12)
        self.assertEqual(one.save(),two.save())

    def test_causal_sensing_and_protected_weights(self):
        net = Routes('private',135)
        net.arrange(3)
        frozen = net.save()
        x = np.random.default_rng(31).normal(size=(3,2,5,512))
        a,b = senses(net,x)
        x[:,1] *= -1
        x[:,0,4] = 0.
        c,d = senses(net,x)
        np.testing.assert_array_equal(query(a,'023>04'),query(c,'023>04'))
        self.assertFalse(np.array_equal(answer(b,'023>04'),answer(d,'023>04')))
        self.assertEqual(net.save(),frozen)

