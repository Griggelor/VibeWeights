"""Lightweight tests for the course, two video protocols and physical control."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
try:
    import numpy as np
except ImportError:
    np = None
else:
    import track11aj as track
    import breakfast11aj as food
    import bench11aj as bench
    from vibeweights.course11aj import Network, ARMS, PARAMS, pairs, schedule, train_course


@unittest.skipIf(np is None, 'optional NumPy')
class LearningTests(unittest.TestCase):
    def test_capacity_and_neural_isolation(self):
        for mode in ARMS:
            net = Network(mode,3)
            self.assertEqual(net.p.size,PARAMS)
            self.assertEqual(net.p.size,50304)
            x = np.random.default_rng(42).normal(size=(6,512))
            before = net.forward(0,x)[1]
            net.update(1,x,np.arange(6))
            self.assertEqual(np.array_equal(before,net.forward(0,x)[1]),mode!='shared')
            self.assertTrue(net.equal(Network.load(net.save())))

    def test_expansion_responds_to_evidence(self):
        for chosen in (0,1):
            net = Network('grow',11)
            for _ in range(12):
                net.loss[chosen] = 9
                net.allocate()
            self.assertEqual(len(net.active(chosen)),72)
            self.assertEqual(len(net.active(1-chosen)),24)
            self.assertFalse(set(net.active(0)) & set(net.active(1)))
        with self.assertRaises(ValueError):
            Network('bad',12)

    def test_paired_examples(self):
        labels = np.arange(120)%5
        a,b,y = pairs(labels,labels,False,128,45)
        for n in (8,16,32,64,128):
            self.assertEqual(y[:n].sum(),n//2)
        self.assertEqual(len(set(zip(a,b))),128)
        self.assertTrue(np.all(a<b))
        np.testing.assert_array_equal(labels[a]==labels[b],y)
        with self.assertRaises(ValueError):
            pairs(np.zeros(20),np.zeros(20),False,12,42)

    def test_restart_at_boundary_and_no_exam_feedback(self):
        rng = np.random.default_rng(11)
        train = {k:(rng.normal(size=(96,512)),np.arange(96)%n)
                 for k,n in [('flower',5),('film',11)]}
        exam = {k:(x[:4],y[:4]) for k,(x,y) in train.items()}
        plan = schedule(19,train)
        a,s = train_course('grow',19,train,plan,exam,True)
        b,t = train_course('grow',19,train,plan)
        self.assertTrue(a.equal(b))
        self.assertEqual(s['steps'],1536)
        self.assertEqual(s['exposures'],t['exposures'])
        self.assertEqual(s['checked'],191*4)


@unittest.skipIf(np is None, 'optional NumPy')
class VisionTests(unittest.TestCase):
    def test_return_and_missing_frame(self):
        series = {t:(None,0 if 11<=t<=14 else 1) for t in range(1,30)}
        self.assertEqual(list(track.episodes(series)),[(10,12,15)])
        del series[12]
        self.assertEqual(list(track.episodes(series)),[])

    def test_appearance_motion_tradeoff(self):
        boxes = np.array([[0,0,10,20],[120,0,10,20]],float)
        features = np.eye(2)
        p = track.locate(boxes[0],boxes[0],features[1],5,boxes,features)
        self.assertEqual(track.score(p['motion'],boxes[1],boxes[:1]),'other')
        self.assertEqual(track.score(p['appearance'],boxes[1],boxes[:1]),'hit')
        self.assertTrue(all(v is None for v in track.locate(None,None,None,7,[],[]).values()))

    def test_clock_excludes_active_step(self):
        spans = [(1,120,'take_glass'),(121,160,'pour_milk'),(161,250,'cut_fruit'),(251,300,'stir_tea')]
        rows = list(food.clocks(spans))
        self.assertIn(('clock',150,('take_glass',),('held','separated','cut_fruit',('cut_fruit','stir_tea'))),rows)
        self.assertIn(('end',120,('take_glass',),('held','added','pour_milk',('pour_milk','cut_fruit'))),rows)

    def test_real_motion_control(self):
        a,b = list(bench.pair(4,17))
        np.testing.assert_array_equal(a[0][-1],b[0][-1])
        self.assertNotEqual(a[2][0],b[2][0])
        self.assertLess(bench.representation(a[0])[1],0)
        self.assertGreater(bench.representation(b[0])[1],0)


@unittest.skipIf(np is None, 'optional NumPy')
class AccessTests(unittest.TestCase):
    def test_reload_and_fallback(self):
        from reader11aj import Reader
        net = Network('grow',19)
        raw = net.save()
        access = Reader(raw,lambda text: text.upper())
        self.assertEqual(access.school.query('film'),'FILM')
        photo = np.ones((1,512))
        film = np.zeros((1,512))
        for c,(key,v) in enumerate((('flower',photo),('film',film))):
            np.testing.assert_array_equal(access.school.query(key,v),
                                          net.forward(c,v)[1][:,:(5,11)[c]])
        a = access.apply(photo,film,'beide')
        b = access.apply(photo,film,'umgekehrt beide')
        self.assertNotEqual(a['branch'],b['branch'])
        self.assertIsNone(access.apply(photo,film,'beide anders'))
        self.assertIsNone(access.apply(photo,None,'beide'))
        self.assertTrue(Network.load(raw).equal(net))

    def test_derived_and_unconnected_pairs(self):
        import types
        from unittest.mock import patch
        mock = types.ModuleType('course11aj')
        mock.SEEDS, mock.tail, mock.material = (), None, None
        with patch.dict(sys.modules,{'course11aj':mock}):
            from diagnose11aj import closure
            from pair11aj import maps, choose
        out = closure([0,1,1],[0,0,1],[1,0,0],np.array([0,2]),np.array([1,1]))
        np.testing.assert_array_equal(out,[1,-1])
        a,b = np.eye(11)[[1,2]],np.eye(11)[[2,1]]
        views = maps(a,b)
        self.assertTrue(np.array_equal(*views['original']))
        self.assertFalse(np.array_equal(*views['ordered']))
        _, covered = choose({k:np.tile(v,(4,1)) for k,v in views.items()},
                            np.arange(8),np.arange(8),np.arange(8)%2)
        self.assertEqual(covered,8)
