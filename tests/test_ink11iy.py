from itertools import combinations
from math import sumprod
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np
import ink11iy as ink
from vibeweights import ink11iy as lab


class Ink(unittest.TestCase):
    def test_splits(self):
        y=[k for k in range(10) for _ in range(74)]
        a=lab.split(y,10)
        b=lab.split(y,11)
        self.assertNotEqual(a,b)
        self.assertEqual(len(set().union(*a)),730)
        self.assertTrue(all(y[i]==k for k,ids in enumerate(a) for i in ids))
        with self.assertRaises(ValueError):
            lab.split(y[:-2],10)

    def test_votes_and_ties(self):
        replies=np.zeros((3,45),dtype=np.int8)
        replies[1]=1
        replies[2,1]=1
        # 0 beats 1, 1 beats 2, 2 beats 0. Each beats all others.
        winners,ties=lab.vote(replies)
        self.assertEqual(winners.tolist(),[0,9,0])
        self.assertEqual(ties,1)
        replies[0,4]=-1
        with self.assertRaises(ValueError):
            lab.vote(replies)
        with self.assertRaises(ValueError):
            lab.vote(replies[:,:-1])

    def test_ridge_and_orientation(self):
        row=(((1,0),1),((0,1),-1))
        self.assertEqual(lab.ridge(row),(500000000,-500000000))
        offer=lab.Offer(lab.centroid(row),lab.ridge(row))
        self.assertEqual(offer.inverted().inverted(),offer)

    def test_no_centering_or_training_pixels_required(self):
        rows=tuple((j,2,-1) for j in range(45))
        centers=tuple((j%3,6,9) for j in range(45))
        head=lab.export(rows,centers)
        x=(2,0,1)
        for j in range(45):
            score=sumprod(rows[j],lab.center(x,centers[j]))
            self.assertEqual(head.score(str(j),x+(1,)),score)
        a=ink.deploy([rows],centers,np.array([x,x,x],dtype=np.int64))
        self.assertEqual(a[0,0].tolist(),list(head.solve((str(j),x+(1,)) for j in range(45))))
        with self.assertRaises(ValueError):
            lab.export(rows[:-1],centers)

    def test_class_feedback_and_unaffected_counts(self):
        matrix=np.array([[int(b==7) for _,b in combinations(range(10),2)]],np.uint8)
        actual=ink.results(np.array([7]),matrix,[6])
        self.assertEqual(actual[:4],(1,0,9,8))
        self.assertEqual(actual[4][7][7],1)

    def test_frozen_calibration_and_unknown_archive(self):
        base,params=ink.calibrated()
        self.assertEqual(len(params[1].motion),144)
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/'fake.npz'
            p.write_bytes(b'wrong')
            with self.assertRaises(ValueError):
                ink.load(p)

    def test_all_paths_on_one_pair(self):
        rng=np.random.default_rng(515)
        data=rng.integers(0,16,size=(730,20)).tolist()
        items={i:tuple(x) for i,x in enumerate(data)}
        ids=lab.split([i//73 for i in range(730)],2)
        origin,first,visits,offers=lab.prepare(items,ids,0,2)
        _,params=ink.calibrated()
        v,_=lab.train(0,first,visits,offers,*params)
        u,_=lab.train(0,first,visits,(offers[0].inverted(),offers[1]),*params)
        self.assertEqual(len(u),13)
        self.assertEqual(v[-2:],u[-2:])
        self.assertNotEqual(v[1],u[1])
