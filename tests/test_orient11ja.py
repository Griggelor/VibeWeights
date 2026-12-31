import unittest
from dataclasses import replace
from math import sumprod
import orient11ja as lab
from vibeweights import orient11ja as ja
from vibeweights.specialists11gh import normalized
from vibeweights.transfer11gz import Decision


class OrientedTransfer(unittest.TestCase):
    def setUp(self):
        self.receiver=ja.Snapshot((2,1),(('a',(5,0)),('b',(-5,0))),(((1,1),1),((-1,1),-1)))
        self.beta=(0,10**7)+(0,)*15

    def test_signed_weight(self):
        r=self.receiver
        self.assertEqual(r.weights(self.beta),(1000,-1000))
        self.assertGreater(r.compile(self.beta)[0],r.combine((1000,1000))[0])
        self.assertEqual(r.compile(self.beta),replace(r,offers=r.offers[::-1]).compile(self.beta))

    def test_drop_rebuilds_peer_evidence(self):
        r=self.receiver
        a=r.without('a')
        self.assertNotEqual(a.design()[0],r.design()[1])
        self.assertEqual(a,replace(r,offers=(r.offers[1],)))
        self.assertEqual(a.without('b').compile(self.beta),tuple(x*1000 for x in normalized(r.own)))
        with self.assertRaises(ValueError):
            a.without('a')

    def test_input_guards(self):
        r=self.receiver
        for changes in (dict(offers=r.offers*2),dict(examples=r.examples*2),
                        dict(own=(0,0)),dict(offers=(('a',(1,2,3)),))):
            with self.assertRaises(ValueError):
                replace(r,**changes)
        for amounts in ((1000,1001),(-1001,100),(False,0),(0,)):
            with self.assertRaises(ValueError):
                r.combine(amounts)
        with self.assertRaises(ValueError):
            r.predict(r.examples[0][0])

    def test_only_realized_bit(self):
        ticket,votes=self.receiver.predict((-1,-1))
        self.assertEqual(ja.targets(ticket,votes,True),(1000,-1000))
        self.assertEqual(ja.targets(ticket,votes,True),
                         ja.targets(Decision(ticket.feature,1-ticket.answer),votes,False))
        with self.assertRaises(ValueError):
            ja.targets(ticket,votes,None)
        self.assertEqual(ja.targets(ticket,(0,1),False),(1000,-1000))

    def test_sign_symmetry(self):
        x=self.receiver.design()[0]
        self.assertEqual(ja.fit([(x,1000),(x,-1000)]),(0,)*17)
        self.assertGreater(sumprod(ja.fit([(x,1000)]),x),0)

    def test_disjoint_foreign_pair(self):
        data=[(None,None,None,(i,i)) for i in range(45)]
        for j in range(45):
            offers,changed=lab.perturb(25000,j,2,data)
            self.assertTrue(changed)
            (other,)=[v for v in offers if v!=j]
            self.assertFalse(set(lab.lab.PAIRS[other])&set(lab.lab.PAIRS[j]))
