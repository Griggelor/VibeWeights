import unittest

from scripts import restore11ev2 as bench
from vibeweights.credit11ep import Trial, Review
from vibeweights.demand11eo import Need
from vibeweights.value11ev import Offer, Returns


class TestSourceMemory(unittest.TestCase):
    def setUp(self):
        self.r = Returns('lesson', ('left','right'))
        self.offer = Offer(Need('0'*64,'space','sun',1),'teacher','left',1)

    def teach(self, i, correct=False, usage=1):
        a = Trial('lesson',i,str(i)*64,str(i+1)*64,'space','sun')
        self.r.register(a,'teacher','left')
        self.r.observe(i,[('space','left')]*usage)
        self.r.review(Review(a.key,1,i+1,usage*correct,usage*(not correct)))
        return a.key

    def predict(self, memory):
        fn = self.r.estimate({'space':1},split=False,memory=memory)
        return fn(self.offer)

    def test_idle_teacher_can_return_without_forced_purchase(self):
        self.teach(0)
        self.assertLess(self.predict('decay'),0)
        for i in range(1,4):
            self.r.observe(i,[])
        self.assertAlmostEqual(self.predict('decay'),.5*(1-5/5.5))
        self.assertLess(self.predict('window'),0)
        self.assertEqual(self.predict('all'),self.predict('window'))

    def test_revision_preserves_age(self):
        key = self.teach(0,usage=12)
        for i in range(1,4):
            self.r.observe(i,[])
        self.r.review(Review(key,2,4,12,0))
        self.assertAlmostEqual(self.predict('decay'),.5*(1-2.5/5.5))
        raw = self.r.pack()
        r = Returns.unpack(raw,bench.ev.ep.pin(raw))
        self.assertEqual(r.estimate({'space':1},split=False,memory='decay')(self.offer),
                         self.predict('decay'))

    def test_last_three_used_rounds(self):
        self.teach(0)
        self.teach(1,True)
        self.teach(2,True)
        self.teach(3,usage=0)
        self.assertEqual(self.predict('all'), self.predict('window'))
        self.teach(4,True)
        self.assertAlmostEqual(self.predict('window'),.5*(1-2.5/8))
        self.assertGreater(self.predict('window'),self.predict('all'))
        with self.assertRaises(ValueError):
            self.predict('unknown')

    def test_unannounced_swap_and_same_prices(self):
        rows = [bench.ev.play(None,g,'decay',160) for g in bench.GROUPS]
        self.assertEqual(len({bench.ev.ep.encode(r['turns'][:10]) for r in rows}),1)
        self.assertNotEqual(rows[1]['turns'][10:],rows[0]['turns'][10:])
        for r in rows:
            d = bench.purchases(r)
            for i,(_,keys) in enumerate(r['turns']):
                self.assertEqual(d['former'][i]+d['other'][i],len(keys))
                self.assertLessEqual(sum(bench.ev.quotes(160,i)[k][1] for k in keys),6)
            self.assertTrue(all(n==0 for n in d['other'][10:10+(d['wait'] or 0)]))

    def test_never_reasked_is_distinct_from_immediate(self):
        row = bench.ev.play(None,'swap','silent',160)
        self.assertIsNone(bench.purchases(row)['wait'])
        for key,(t,_) in bench.ev.quotes(160,10).items():
            if t!=bench.ev.ep.source(160,0,14).choice(bench.ev.TEACHERS):
                row['turns'][10][1].append(key)
                break
        self.assertEqual(bench.purchases(row)['wait'],0)


class TestPeriodRisk(unittest.TestCase):
    def test_exact_posterior_by_exhaustive_segmentation(self):
        from itertools import product
        from vibeweights.value11ev import _period_risks
        # Include the boundary just before the next prediction. Compute a
        # separate predictive probability for each of the 16 histories.
        rounds = [[('a',True),('b',True)],[('a',False)],[],[('b',False),('a',False)]]
        for rate in (.05,.43):
            joint = _period_risks(rounds, ('a','b'), restart=rate)
            for teacher in ('a','b'):
                weighted = total = 0.
                for splits in product((False,True),repeat=len(rounds)):
                    p = 1.
                    n = {'a':[.5,4.5], 'b':[.5,4.5]}
                    for row, reset in zip(rounds,splits):
                        for source, failed in row:
                            i = 0 if failed else 1
                            p *= n[source][i]/sum(n[source])
                            n[source][i] += 1
                        p *= rate if reset else 1-rate
                        if reset:
                            n = {'a':[.5,4.5], 'b':[.5,4.5]}
                    weighted += p*n[teacher][0]/sum(n[teacher])
                    total += p
                self.assertAlmostEqual(joint[teacher], weighted/total, places=14)

    def test_disjoint_verdicts_and_uncertainty(self):
        from vibeweights.value11ev import _period_risks
        rows = [[('a',False),('b',True)]]*6 + [[('a',True)]*4]
        take = lambda data: _period_risks(data,('a','b'),shared=False)['b']
        self.assertAlmostEqual(take(rows),take([[('b',True)]]*6+[[]]))
        self.assertGreater(take(rows),_period_risks(rows,('a','b'))['b'])
        self.assertAlmostEqual(take(rows+[[]]*800),.1,places=12)
        for rate in (0,1,-1,float('nan')):
            with self.assertRaises(ValueError):
                _period_risks(rows,('a','b'),restart=rate)

    def test_changed_review_replaces_earlier_vote(self):
        def evidence(reversed_first):
            r = Returns('lesson', ('left','right'))
            a = Trial('lesson',0,'0'*64,'1'*64,'space','sun')
            r.register(a,'teacher','left')
            r.observe(0,[('space','left')])
            r.review(Review(a.key,1,1,int(not reversed_first),int(reversed_first)))
            r.observe(1,[])
            r.observe(2,[])
            if reversed_first:
                r.review(Review(a.key,2,3,1,0))
            return r
        for memory in ('shared','separate'):
            o = Offer(Need('0'*64,'space','sun',1),'teacher','left',1)
            def value(flipped):
                return evidence(flipped).estimate({'space':1},memory=memory)(o)
            self.assertEqual(value(False),value(True))
