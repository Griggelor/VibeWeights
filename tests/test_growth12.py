from copy import deepcopy
import json
import unittest

from vibeweights import growth12 as g


class Growth(unittest.TestCase):
    def setUp(self):
        self.xs = [f'{i:06b}' for i in range(24)]
        self.check = [f'{i:06b}' for i in range(24,32)]
        self.ys = [2*int(x[-1])-1 for x in self.xs]
        self.labels = {x:int(x[-1]) for x in self.check}

    def offer(self,source='a',flip=False):
        values = [-y if flip else y for y in self.ys]
        t = g.ticket(source,'skill',self.xs,values,self.check)
        return g.review(json.loads(g.encode(t)),g.digest(t),self.labels)

    def test_select_survives_weak_teacher(self):
        strong,weak = self.offer(),self.offer('b',True)
        parent = g.select([strong],'strict')
        self.assertEqual(parent,g.select([strong,weak],'strict'))
        self.assertEqual(parent,g.select([weak,strong],'strict'))
        self.assertEqual(g.select([weak],'strict'),{})
        self.assertEqual(g.select([strong,weak],'last')['skill']['source'],'b')
        for x in range(32,64):
            self.assertEqual(g.infer(parent['skill']['cell'],f'{x:06b}'),x%2)

    def test_bound_receipt(self):
        ticket = g.ticket('a','s',self.xs,self.ys,self.check)
        original = g.digest(ticket)
        ticket['predictions']['linear'][0] ^= 1
        with self.assertRaises(ValueError):
            g.review(ticket,original,self.labels)
        with self.assertRaises(ValueError):
            g.review(ticket,g.digest(ticket),self.labels)
        with self.assertRaises(ValueError):
            g.review(ticket,g.digest(ticket),{})
        with self.assertRaises(ValueError):
            g.ticket('x','s',self.xs,self.ys,[self.xs[0]])

    def test_invalid_training(self):
        for bad in (self.ys[:-1], self.ys[:-1]+[float('inf')], self.ys[:-1]+[True]):
            with self.assertRaises(ValueError):
                g.propose(self.xs,bad)
        with self.assertRaises(ValueError):
            g.propose(self.xs+[self.xs[0]],self.ys+[1])
        with self.assertRaises(ValueError):
            g.propose(self.xs,self.ys,[[1]]*24)
        with self.assertRaises(ValueError):
            g.infer(None,'x')

    def test_json_isolation_and_ties(self):
        first,second = self.offer(), self.offer('b')
        kept = g.select([first,second])
        self.assertEqual(kept['skill']['source'],'a')
        active = g.detach(kept)
        first[0]['cell']['bias'] = 9999
        self.assertNotEqual(kept['skill']['cell']['bias'],9999)
        kept['skill']['cell']['bias'] = -9999
        self.assertNotEqual(active['skill']['bias'],-9999)
        self.assertEqual(set(active['skill']),{'weights','bias','kind'})

    def test_invalid_replay(self):
        original = self.offer()
        with self.assertRaises(ValueError):
            g.select([original,original])
        other = self.offer('b')
        for k,bad in [('evidence','new'),('total',0),('hits',-1),('source','bad')]:
            copy = deepcopy(other)
            copy[0][k] = bad
            with self.assertRaises(ValueError):
                g.select([original,copy])

    def test_logit_bias_and_nonlinearity(self):
        values = [10+int(x[-1]!=x[-2]) for x in self.xs]
        w = g.sparse(self.xs,values,True)
        self.assertEqual(w,g.sparse(self.xs,[v-777 for v in values],True))
        for i in range(64):
            x = f'{i:06b}'
            self.assertEqual(g.infer(w,x),int(x[-1]!=x[-2]))

    def test_withdrawal(self):
        offers = [self.offer(),self.offer('b')]
        encoded = g.encode(offers)
        ledger = g.restore(encoded,g.digest(offers))
        self.assertEqual(g.withdraw(ledger,['a']),g.select(offers[1:],'strict'))
        self.assertEqual(g.withdraw(ledger,['b','a']),{})
        self.assertEqual(offers,ledger)
        with self.assertRaises(ValueError):
            g.restore(encoded+b' ',g.digest(offers))
        with self.assertRaises(ValueError):
            g.withdraw(ledger,['c'])
