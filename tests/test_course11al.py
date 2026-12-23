import sys
import unittest
from pathlib import Path

try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
    from vibeweights.bridges11al import acquire, examples, leverage, count_components
    from vibeweights.self11al import Linked, options, probe, reports, interventions, choose, learn
    from vibeweights.course11al import PAUSES
    from cube11al import align, errors
    from material11al import windows, PEOPLE
    from imagine11al import rehearsal
    from balance11al import confusion


@unittest.skipIf(np is None, 'optional numpy')
class SelfModel(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(42)
        self.data = [(rng.normal(size=(48,512)),np.arange(48)%6) for _ in range(3)]

    def test_owner_card_matches_live_updates_and_isolation(self):
        for private in range(3):
            net = Linked(private,44)
            saved = Linked.load(net.save())
            for focus in range(3):
                measured = probe(net,self.data,focus,71)
                np.testing.assert_array_equal(net.card()[focus],measured>0)
                self.assertTrue(net.equal(saved))
                self.assertEqual(len(net.active(focus)),48)

    def test_false_card_is_revisable_from_evidence(self):
        net = Linked(0,14)
        v = reports(net,2,np.array([0.,.1,.1]),.02)
        self.assertFalse(np.array_equal(v['wrong'],v['accurate']))
        np.testing.assert_array_equal(v['corrected'],v['accurate'])
        noisy = reports(net,2,np.zeros(3),.02)
        self.assertFalse(np.array_equal(noisy['corrected'],v['accurate']))

    def test_estimator_learns_effect_in_both_directions(self):
        rows = np.zeros((20,6))
        rows[10:,0] = 1
        report = np.array([1.,0.,1.])
        for sign,wanted in [(1,0),(-1,1)]:
            model = learn(rows,sign*rows[:,0])
            self.assertEqual(choose(model,np.ones(3),0,report)[0],wanted)

    def test_planning_commits_no_branch(self):
        net = Linked(1,63)
        saved = Linked.load(net.save())
        answer, values = rehearsal(net,self.data,self.data,0,45)
        self.assertEqual(values[answer],min(values))
        self.assertEqual(options(0),[1,2])
        for a,b in zip(interventions(net,self.data,0,45),interventions(net,self.data,0,45)):
            self.assertTrue(a.equal(b))
            self.assertFalse(a.equal(saved))
        self.assertTrue(net.equal(saved))


@unittest.skipIf(np is None, 'optional numpy')
class Evidence(unittest.TestCase):
    def test_every_subject_has_a_break_and_no_person_overlap(self):
        self.assertEqual(sorted(PAUSES),[0,1,2])
        self.assertEqual(sorted(p for a in PEOPLE for part in a for p in part),list(range(1,11)))

    def test_disjoint_windows_and_transition_rejected(self):
        data = np.ones((192,7))
        data[66,-1] = 2
        self.assertEqual([i for i,_ in windows(data,1,0)],[0,128])

    def test_missing_link_scores_above_repeat(self):
        x = np.eye(2)[[0,1,1]]
        y = np.eye(2)[[0,1,0]]
        v = leverage(x,y,[0,1])
        self.assertGreater(v[2],v[0])
        self.assertEqual(count_components([0,7,6]),9)

    def test_disjoint_pair_grid_and_budget(self):
        labels = [np.repeat(np.arange(6),16)]*3
        ids,truth,codes = examples(45,1,labels,False)
        self.assertEqual(len(set(codes)),24)
        self.assertFalse(set(codes) & set(examples(45,1,labels,True)[2]))
        x,y = [np.eye(6)[labels[1][idx]] for idx in ids]
        for policy in ('bridge','uncertain','random'):
            log = []
            def reply(i):
                self.assertNotIn(i,log)
                log.append(i)
                return truth[0,i]
            models,paid = acquire(x,y,reply,'ordered',policy,20)
            self.assertEqual(len(models),5)
            self.assertEqual(len(paid),128)
            self.assertEqual(log,paid)

    def test_answer_imbalance_exposed(self):
        self.assertEqual(confusion(np.array([1,-1,-1,-1]),np.zeros(4,bool)),[0,3])

    def test_camera_alignment_keeps_future_out_of_inputs(self):
        times = np.arange(100)*.1
        mapping = np.repeat(np.arange(100),3)
        conf = np.ones(100)
        conf[5] = 0.
        prev,t,f,r = align(mapping,times,conf)
        self.assertTrue((prev==t-6).all() and (f==t+5).all())
        np.testing.assert_array_equal(mapping[r],t)
        self.assertNotIn(5,prev)
        np.testing.assert_array_equal(align(mapping,times*1000,conf),[prev,t,f,r])
        with self.assertRaises(ValueError):
            align(mapping,times*.5,conf)

    def test_distance_measure_accounts_for_motion_and_force(self):
        y = np.zeros((3,3))
        pred = y.copy()
        pred[0,0] = .03
        row = errors(y,pred,np.array([True,False,False]),np.array([False,True,False]))
        self.assertEqual(row['all']['mm_sum'],30.)
        self.assertEqual(row['still']['within20'],2)
        self.assertEqual(row['no_force']['n'],2)

    def test_force_offsets_and_short_spikes_are_rejected(self):
        from force11al import contact
        trace = np.full((1000,3),.12)
        trace[250:290,:2] += .2
        trace[350:800,0] += .3
        self.assertIsNone(contact(trace)[2])
        trace[500:600,1] += .2
        self.assertEqual(contact(trace)[2],500)
