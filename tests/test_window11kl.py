"""Producer counterexamples, clocks and sealed future questions from KK through KM."""
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np
from scripts import schools11kk as kk, window11kl as kl, pause11km as km


class Separation(unittest.TestCase):
    def test_exact_cutoff_and_empty(self):
        index = kk.Exclusion()
        index.add('abcd',np.array([1]))
        self.assertTrue(index.near('edcba'))
        self.assertTrue(index.near('aabbcd'))
        self.assertFalse(index.near('abcdef'))
        with self.assertRaises(ValueError):
            index.near([])

    def test_index_matches_exhaustive(self):
        gen = Random(291)
        index, held = kk.Exclusion(), []
        for n in range(1,28):
            words = set(gen.sample(range(43),n))
            held.append(words)
            index.add(words,np.array([n]))
        for _ in range(400):
            q = set(gen.choice(held))
            for _ in range(gen.randrange(15)):
                q.add(gen.randrange(50))
            want = any(5*len(q & s) >= 4*len(q | s) for s in held)
            self.assertEqual(index.near(q),want)

    def test_pins_and_undercoverage(self):
        with TemporaryDirectory() as d:
            for name in kk.FILES:
                (Path(d)/name).write_bytes(b'changed')
                with self.assertRaisesRegex(ValueError,'changed source'):
                    kk.source(d,name)
        with self.assertRaisesRegex(ValueError,'insufficient'):
            kk.allocate([],[(0,'one','thread','one answer')])

    def test_disagreeing_annotations(self):
        names = ','.join('c'+str(i) for i in range(28))
        header = f'text,id,author,subreddit,link_id,x,y,rater_id,skip,{names}\n'
        one = 'Test,1,Frank,x,3,x,y,1,0,1'+',0'*27+'\n'
        for other in (one,one.replace('Test','Other').replace('y,1','y,2')):
            with patch.object(kk,'source',side_effect=[header+one,header+other,header]):
                with self.assertRaisesRegex(ValueError,'inconsistent'):
                    list(kk.comments('none'))

    def test_no_extra_members_or_other_manifest(self):
        with TemporaryDirectory() as d:
            path = Path(d)/'kk.json'
            path.write_bytes(kl.jo.wire(dict(schema='vw-pools-1',published=0)))
            np.savez(Path(d)/'pools.npz',extra=[1])
            with self.assertRaisesRegex(ValueError,'different KK'):
                kl.pools(d)
            with self.assertRaisesRegex(ValueError,'members'):
                kl.pools(d,kl.jo.digest(path.read_bytes()))

    def test_actual_lesson_indices(self):
        samples = np.arange(24)[None,:,None]
        for t in range(13):
            batch = kl.questions(-np.ones((1,10,1),int),samples,t).ravel()
            expected = [i for i in range(12) if t in (i, max(0,i-2))]
            self.assertEqual(batch.tolist(),[-1]*10+[x for i in expected for x in (2*i,2*i+1)])

    def test_proposals_cannot_see_later_own_examples(self):
        x = np.random.default_rng(47).integers(0,20,size=(4,36,32))
        _,local,native,banks = next(kl.prepare(x,82))
        model = kl.kd.load(kl.kd.ARCHIVE/'kd_fit.json')
        with patch.object(kl.jo,'isolated') as isolate:
            a = kl.evaluate(model,local,native,banks,x[::2,:10])
            local[:,8:] = 1
            b = kl.evaluate(model,local,native,banks,x[::2,:10])
        self.assertEqual(isolate.call_count,2)
        for t in range(4):
            self.assertEqual(a[t]['own'][0],b[t]['own'][0])
            self.assertEqual(a[t]['cases']['all']['scores']['kd'][0],
                             b[t]['cases']['all']['scores']['kd'][0])
        self.assertNotEqual(a[4]['own'][0],b[4]['own'][0])


class Replay(unittest.TestCase):
    def setUp(self):
        gold = [j//2 for j in range(16)]
        wrong = [(j+1)%8 for j in gold]
        self.stages = []
        for t in range(13):
            # Immediate lesson wrong locally, later ones on same snapshot right.
            size = 0 if t == 12 else 3 if not t else 2 if t < 10 else 1
            def offer(revision,answers):
                return dict(revision=revision,scores={'kd':['stamp',wrong*5+answers*size]})
            self.stages.append(dict(own=['stamp',wrong*5+([*wrong]+gold*(size-1) if size else [])],
                                    cases=dict(all=offer('A',gold),none=offer('B',wrong))))

    def test_delayed_teaching_uses_right_snapshot(self):
        now = km.episode(self.stages,'all','kd',0)['arms']
        late = km.episode(self.stages,'all','kd',2)['arms']
        self.assertEqual(now['always'][0],[192,192,192,0,0,0,192,0,192])
        self.assertEqual(late['always'][0],[192,192,16,0,0,0,192,0,192])
        self.assertEqual(late['learned'][1][:4],['initial_probe','waiting','waiting','positive'])
        self.assertEqual(now['learned'][0],[192,176,176,0,16,0,192,16,176])

    def test_content_switch_resets_grant(self):
        for mode in ('fall','rise'):
            arms = km.episode(self.stages,mode,'kd',0)['arms']
            self.assertEqual(arms['always'][0][1],96)
            self.assertEqual(arms['learned'][1][6],'initial_probe')
            for _,reasons in arms.values():
                self.assertEqual(reasons[-1],'withdrawn')

    def test_invalid_predictions_and_truncation(self):
        for wrong in (True,8,-1):
            self.stages[0]['own'][1][80] = wrong
            with self.assertRaises(ValueError):
                km.episode(self.stages,'all','kd',0)
        self.stages[0]['own'][1] = [1]*95
        with self.assertRaises(ValueError):
            km.episode(self.stages,'all','kd',0)
