import unittest
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np

from vibeweights import judge11jc as jc
from vibeweights.orient11ja import Snapshot
import judge11jc as app


class JudgeTest(unittest.TestCase):
    def setUp(self):
        self.obs = (((1,1),1),((-1,-1),-1))
        self.view = Snapshot((0,2),(('x',(1,0)),('z',(-1,0))),self.obs)
        self.beta = (0,10**7)+(0,)*15

    def test_matched_effect(self):
        rows = jc.comparison(self.view,self.beta)
        self.assertEqual(len(rows),11)
        for plain,added in zip(rows[:-1:2],rows[1:-1:2],strict=True):
            self.assertEqual(tuple(a-b for a,b in zip(added,plain)),rows[-1])
        self.assertEqual(rows[0],(2000000000,0))
        self.assertEqual(rows[2],(0,0))
        self.assertEqual(rows[0],rows[4])
        self.assertEqual(rows[0],rows[6])

    def test_mask_is_blind_to_own_direction(self):
        base = replace(self.view,own=(1,0))
        opposite = replace(base,own=(-1,0))
        left = jc.comparison(base,app.frozen())
        right = jc.comparison(opposite,app.frozen())
        self.assertEqual(left[8],right[8])
        self.assertNotEqual(left[-1],right[-1])
        design = self.view.design()
        for k in (2,7,11,14):
            beta = tuple(10**7*int(i==k) for i in range(17))
            self.assertEqual(jc.credits(design,beta,masked=True),(0,0))

    def test_order_and_removal(self):
        self.assertEqual(jc.comparison(self.view,self.beta),
                         jc.comparison(replace(self.view,offers=self.view.offers[::-1]),self.beta))
        remaining = self.view.without('z')
        self.assertEqual(jc.comparison(remaining,self.beta)[2],(10**9,0))
        self.assertEqual(set(jc.comparison(remaining.without('x'),self.beta)),{(0,10**9)})

    def test_invalid_factors(self):
        for beta in (self.beta[1:],(False,)*17,self.beta+(0,)):
            with self.assertRaises(ValueError):
                jc.comparison(self.view,beta)
        with self.assertRaises(ValueError):
            jc.credits((),self.beta,masked=1)

    def test_tied_digit_reverses(self):
        # All three leading digits beat the rest. The first three form a cycle.
        ballots = np.zeros((2,2,45),dtype=np.uint8)
        ballots[0,:,app.lab.PAIRS.index((0,2))]=1
        ballots[1,:,0]=1
        a,b = app.score(np.array([0,2]),ballots,[],[[(1,)]*45]*2)
        self.assertEqual((a[0],a[1],a[6]),(1,2,1))
        self.assertEqual((b[0],b[1],b[7:9]),(0,0,(1,0)))
        self.assertEqual(app.score(np.array([2,2]),ballots,[],[[(1,)]*45]*2)[0][6],2)

    def test_unbound_input(self):
        with TemporaryDirectory() as root:
            p = Path(root)/'wrong.npz'
            p.write_bytes(b'unknown')
            with self.assertRaisesRegex(ValueError,'different AV'):
                app.images(p,300,400)

    def test_ja_reuse_and_isolated_execution(self):
        rng=np.random.default_rng(42)
        x=rng.integers(0,16,(1000,9))
        y=np.arange(1000)%10
        a=next(app.school(27536,(x,y,x[:6],y[:6]),app.frozen()))
        self.assertEqual(a[:2],(27536,0))
        self.assertEqual(len(a[4]),11)
        self.assertTrue(all(sum(map(sum,row[4]))==6 for row in a[4]))
