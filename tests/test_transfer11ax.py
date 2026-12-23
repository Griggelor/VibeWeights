import sys
import unittest
from pathlib import Path
import numpy as np
from vibeweights.transfer11ax import Lexicon,Revision,decode,kernel
from vibeweights.review11ax import simplify
from vibeweights.page11ax import scan,locate,numbers
from vibeweights.search11ax import discover,evaluate
from vibeweights.ground11av import basis,good
from vibeweights.workshop11ax import Workshop
from vibeweights.campus11au import Agenda
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
try:
    from context11ax import stream,compare
    from material11ax import combinations
finally:
    sys.path.pop(0)


class Tests(unittest.TestCase):
    def test_novel_language(self):
        lex=Lexicon({'Zwei Zahlungen':0,'Rechteckumfang':1},2)
        self.assertEqual(list(decode(lex.predict(['Rechteckumfänge','123']))),[1,-1])
        words=list(lex.cues)
        self.assertTrue(np.allclose(kernel(words,['Zahlungen']),kernel(words,['Zahlungen','Test'])[:1]))

    def test_revision(self):
        x=combinations()[0][:64]
        w=np.eye(basis(x).shape[1])[[1,2]]
        mem=Revision(w,x)
        p=np.ones(2)/2
        for _ in range(10):
            mem.forecast('Haus',p,'recent')
            mem.observe('Haus',np.array([3,5]),3)
        mem.observe('Haus',np.array([3,5]),5)
        copy=Revision(w,x)
        copy.load(mem.state())
        self.assertEqual(copy.forecast('Haus',p,'recent').argmax(),1)
        self.assertEqual(copy.forecast('Haus',p,'cumulative').argmax(),0)
        self.assertTrue(np.allclose(copy.forecast('Schule',p,'recent'),p))

    def test_separate_trials(self):
        train,test=combinations()
        self.assertFalse(set(map(tuple,train))&set(map(tuple,test)))
        self.assertTrue(all(k.startswith('Gast') for k,*_ in stream(5,400,True)))

    def test_variable_page(self):
        page=np.zeros((80,200),np.uint8)
        for y in [20,45,75]:
            for i,n in enumerate([2,1,1,1,2]):
                page[y,40*i:40*i+14*n]=230 if i!=1 else 61
        rows=scan(page)
        self.assertEqual(len(rows),3)
        for r in ['Zeile 2 von unten, markierte Felder von links',
                  'Zeile 2 von oben, Felder 5/3/2/1 von rechts']:
            self.assertEqual(list(map(len,locate(rows,r))),[2,1,1,2])
        for r in ['Zeile 4 von unten, markierte Felder von links',
                  'Zeile 1 von oben, Felder 0/1/2/3 von links','']:
            self.assertIsNone(locate(rows,r))

    def test_place_value_and_zero(self):
        class Hand:
            def read(self,x):
                return np.rint(9*x[:,0]).astype(int)
        ink=np.repeat(np.array([255,0,85,0,0])[:,None],196,axis=1)
        self.assertEqual(list(numbers(Hand(),[ink[:2],ink[2:]])),[90,300])

    def test_discovery_and_reuse(self):
        x,y=combinations()
        target=lambda z:np.sqrt(z[:,0]+z[:,1])
        expr,cost=discover(x[:48],target(x[:48]),[])
        self.assertTrue(good(evaluate(expr,y),target(y)).all())
        self.assertEqual(discover(x[:48],target(x[:48]),[expr],depth=0)[0],expr)
        self.assertIsNone(discover(x[:48],target(x[:48]),[],depth=0)[0])

    def test_simplification_reversible(self):
        x=combinations()[0]
        w=np.eye(basis(x).shape[1])[[1,2]]
        w[0,2]=1.e-9
        w[1,2]=np.pi
        old=w.copy()
        v,den=simplify(w,x)
        self.assertEqual(list(den),[1,0])
        self.assertTrue(np.array_equal(w,old))
        self.assertTrue(good(basis(x)@v.T,basis(x)@w.T).all())

    def test_registry_grows(self):
        w=Workshop.__new__(Workshop)
        w.plan=Agenda([],319)
        w.known={'Kreis':['times',0,0]}
        w.sync()
        w.plan.observe(w.plan.choose(),.5)
        w.known['Zusatz']=['max',0,1]
        w.sync()
        self.assertEqual(len(w.plan.stats),2)
        self.assertEqual(w.answer('Zusatz',np.array([[2,4,0,0]]))[0],4)
        self.assertEqual(w.plan.t,1)
