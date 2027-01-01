import dataclasses
import unittest

from vibeweights import host_choice12 as hc


def offer(d='symbol',q='one',sign=1):
    return hc.Offer(d,q,'a',(1.,0.4),True,(sign,)*192)


class ChoiceTests(unittest.TestCase):
    def test_decision(self):
        for method in hc.METHODS:
            self.assertEqual(hc.choose(method,'a',1,None,2),'a')
            with self.assertRaises(ValueError):
                hc.choose(method,'a',1,'b',float('nan'))
        for method in ('output','latent','rate'):
            self.assertIsNone(hc.choose(method,None,-2,'b',0))
            self.assertEqual(hc.choose(method,'a',.1,'b',.1),'a')
            self.assertEqual(hc.choose(method,'a',.1,'b',.11),'b')
            self.assertEqual(hc.choose(method,'a',-.2,'b',-.1),'a')
        self.assertEqual(hc.choose('overwrite','a',1,'b',0),'b')
        self.assertEqual(hc.choose('fill','a',0,'b',1),'a')
        self.assertEqual(hc.choose('fill',None,0,'b',0),'b')

    def test_latent_sign_is_learned_per_host(self):
        a,b = offer(),offer(q='two',sign=-1)
        c,d = offer(q='three'),offer(q='four',sign=-1)
        for forward in (True,False):
            labels = {a:forward,b:not forward}
            scores = hc.assess('latent',labels,[c,d])
            self.assertEqual(scores[c.key]>0,forward)
            self.assertEqual(scores[d.key]>0,not forward)
            plain = hc.assess('output',labels,[c,d])
            self.assertEqual(plain[c.key],plain[d.key])

    def test_budget_and_order(self):
        pool = [offer(d,str(i),(-1)**i) for d in hc.DOMAINS for i in range(12)]
        def collect(n,active):
            asked = []
            def feedback(o):
                asked.append(o)
                return int(o.subject)%3>0
            labels = hc.probe(pool,feedback,n,active=active)
            self.assertEqual(asked,list(labels))
            self.assertEqual(len(set(asked)),3*n)
            return labels
        full = collect(12,True)
        self.assertEqual(full,collect(12,False))
        self.assertEqual(list(full)[:18],list(collect(6,True)))
        for data,n in ((pool,13),(pool,2),(pool+[pool[0]],3)):
            with self.assertRaises(ValueError):
                hc.probe(data,lambda o:True,n)
        with self.assertRaises(ValueError):
            hc.probe(pool,lambda o:'answer',4)

    def test_invalid_inputs(self):
        for kwargs in (dict(gaps=()),dict(gaps=(-1.,)),dict(gaps=(float('inf'),)),
                       dict(features=(128,)*192),dict(domain='invalid'),dict(stopped=1)):
            with self.assertRaises(ValueError):
                dataclasses.replace(offer(),**kwargs)
        with self.assertRaises(ValueError):
            hc.fit({offer():True,offer(sign=-1):False},True)
        with self.assertRaises(ValueError):
            hc.fit({offer():1},True)
        with self.assertRaises(ValueError):
            offer(sign=0).inputs(True)
