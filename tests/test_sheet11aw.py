import sys
import unittest
from pathlib import Path
import numpy as np
from vibeweights.sheet11aw import Notebook, Inquiry, scan, recognize, good
from vibeweights.ground11av import basis
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
try:
    from paper11aw import render, ROWS, TASKS
    from worksheet11aw import shuffle_schedule
    from dialog11aw import QUERIES
finally:
    sys.path.pop(0)


class Tests(unittest.TestCase):
    def setUp(self):
        self.rng=np.random.default_rng(42)
        self.x=self.rng.integers(1,10,(384,4)).astype(float)
        self.y=self.x[:,0]*self.x[:,1]+self.x[:,2]
        self.book=Notebook(np.zeros((1,basis(self.x).shape[1])),{})

    def test_grouping(self):
        for i in range(len(self.x)):
            self.book.learn('Preis',self.x[i],self.y[i])
            self.book.learn('Kosten',self.x[i],self.y[i])
        self.assertEqual(self.book.cues,{'Preis':1,'Kosten':1})
        self.assertTrue(good(self.book.solve(np.ones(len(self.x),int),self.x),self.y).all())
        self.assertEqual(len(self.book.w),2)

    def test_scrambled(self):
        for x,y in zip(self.x,self.rng.permutation(self.y)):
            self.book.learn('Kosten',x,y)
        self.assertFalse(self.book.cues)

    def test_notes(self):
        self.book.link('Größe berechnen',0)
        old=self.book.route('Größe bestimmen')
        self.book.notes['Größe bestimmen heute']=1
        self.assertEqual(old,self.book.route('Größe bestimmen'))
        self.assertEqual(self.book.route('Größe bestimmen heute')[0],1)

    def test_shapes(self):
        for test in (False,True):
            ink=np.zeros((4,6,14,14),np.uint8)
            values=np.arange(24).reshape(4,6)+30
            ink[:,:,3:11,4:10]=values[:,:,None,None]
            marks=np.tile(np.array([1,0,1,1,1,0],np.uint8),(4,1))
            page=render(self.rng,ink,marks,test)
            refs=[ROWS[j]+' Zeile, '+('unterstrichen' if j%2 else 'Felder 6 2 3 1') for j in (3,1,2,0)]
            x,ok=scan(page,refs)
            self.assertTrue(ok.all())
            predicted=np.rint(x.max(2)*255)
            for i,j in enumerate((3,1,2,0)):
                np.testing.assert_array_equal(predicted[i],values[j,[0,2,3,4] if j%2 else [5,1,2,0]])

    def test_blank(self):
        _,ok=scan(np.zeros((1,122,166),np.uint8),['erste Zeile, unterstrichen']*4)
        self.assertFalse(ok.any())

    def test_scale(self):
        with self.assertRaises(ValueError):
            recognize(None,np.zeros((6,196),np.float32))

    def test_timing(self):
        s=['hands','a','b','hands','c']*30
        mixed=shuffle_schedule(s,12)
        self.assertNotEqual(s,mixed)
        self.assertEqual(s.count('hands'),mixed.count('hands'))
        self.assertEqual([x for x in mixed if x!='hands'],list('abc'*30))

    def test_question_cap(self):
        q=Inquiry()
        p=np.ones((64,4,9))/9
        valid=np.arange(64)>10
        a=q.pick(p,np.ones(64),valid)
        self.assertEqual(len(set(a[0])),8)
        self.assertTrue(valid[a[0]].all())
        q.observe(a,np.ones(8,int))
        self.assertEqual(q.count.sum(),8)
        self.assertEqual(q.reward.sum(),8)
        self.assertFalse(len(q.pick(p,np.ones(64),~np.ones(64,bool))[0]))

    def test_question_split(self):
        old={s for _,a,b,_ in TASKS for s in a+b}
        self.assertEqual(len(QUERIES),60)
        self.assertFalse(set(QUERIES)&old)
        self.assertEqual(len({s for _,_,b,_ in TASKS for s in b}),90)

if __name__=='__main__':
    unittest.main()
