"""Teaching, separation, replay and counterfactual checks on small generated data."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
try:
    import numpy as np
except ImportError:
    np = None
else:
    from vibeweights.action11ah import feature, position, Motion, Readout
    from vibeweights.learning11ah import Methods, Query, Pupil
    from video11ah import prefix, visible, SPLITS, targets


@unittest.skipIf(np is None, 'optional NumPy')
class LearningTests(unittest.TestCase):
    def test_restore_with_optimizer_and_rng(self):
        x = np.arange(600).reshape(100,6)/600
        y = np.eye(2)[np.arange(100)%2]
        model = Pupil(2013)
        model.learn(x,y)
        checkpoint = model.save()
        clone = Pupil.load(checkpoint)
        for m in (model, clone):
            m.learn(x[:3], y[:3])
        self.assertEqual(model.step, 24)
        np.testing.assert_array_equal(model.scores(x),clone.scores(x))
        self.assertEqual(Pupil.load(checkpoint).step,12)
        with self.assertRaises(ValueError):
            model.learn(x, y[1:])

    def test_learning_on_separable_example(self):
        m = Pupil(7)
        x = np.eye(5)
        m.learn(x,x,steps=60)
        np.testing.assert_array_equal(m.scores(x).argmax(1), np.arange(5))

    def test_linguistic_composition_and_missing_input(self):
        r = Methods().fit([('name flower', ('flower','name')), ('name clip', ('clip','name')),
                           ('trace clip', ('clip','path')), ('trace flower', ('flower','path'))])
        self.assertEqual(r.choose('please trace this clip',{'clip','plan'}), ('clip','path'))
        self.assertIsNone(r.choose('please trace this clip',{'clip'}))
        self.assertIsNone(r.choose('trace clip',{'clip','plan'},True))
        self.assertIsNone(r.choose('unknown',{'clip','plan'}))

    def test_one_paid_intervention_and_abstention(self):
        m = Query()
        a = np.array([[0,1,0,0,-1], [1,1,1,1,-1], [0,0,0,0,-1]])
        m.fit(['second','direct','none'],a,np.ones(3))
        self.assertEqual([m.choose(k) for k in ('second','direct','none')], [1,0,4])
        np.testing.assert_allclose(m.rewards(a,[1,1,1])[0],[-1,.92,-1.08,-1.08,0])

    def test_group_disjointness_and_no_future_values(self):
        self.assertEqual(sum(map(len,SPLITS.values())),25)
        self.assertEqual(set.union(*SPLITS.values()),set(range(1,26)))
        a = np.zeros((29,48,64), dtype=np.uint8)
        b = a.copy()
        b[25:, :, 2:6] = 220
        rows = [(0,1,1,f) for f in (a,b)]
        for mode in ('normal','middle','last','reverse','shuffle','earlier','occlusion','cut'):
            left,right = visible(rows,mode)
            for x,y in zip(left,right):
                np.testing.assert_array_equal(x,y)
        self.assertNotEqual(*targets(rows)[1])

    def test_signed_temporal_features(self):
        frames = np.zeros((20,48,64))
        for i in range(len(frames)):
            frames[i,:,i+5:i+10] = 250
        a,b = feature(frames),feature(frames[::-1])
        self.assertGreater(a[1][1],0)
        self.assertLess(b[1][1],0)
        self.assertLess(position(frames[:5]),position(frames[-5:]))
        m = Motion().fit([a,b], np.eye(2),np.array([.6,.01]))
        scores, _, forecast,_ = m.predict([a,b])
        self.assertGreater(forecast[0],forecast[1])
        with self.assertRaises(ValueError):
            feature(frames[:10])
        with self.assertRaises(ValueError):
            feature(frames+256)
