"""The first purchase is common and the second one sees a closed prefix only."""
from unittest import TestCase
from unittest.mock import patch

from scripts import reallocate11fy as fy
from vibeweights.assess11fa import PRICE, pin
from vibeweights.reallocate11fy import Predictor, Window, tranche


class Refill(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = fy.fr.fit.load()
        cls.predictors = fy.load()
        cls.parent,cls.state,_ = fy.fr.fa.history('stable',448)
        cls.blocks = tuple(fy.fr.stream(448,0,'temporary')[1])

    def play(self,blocks,trace,at=9):
        return fy.episode(self.models,self.predictors,448,'stable','routine',
                          self.parent,self.state,blocks,at,trace=trace)

    def test_one_price_common_early_contacts_and_frozen_prefix(self):
        requests = []
        real = fy.fr.fa.request
        def ask(seed,group,profile,parent,c,a):
            requests.append((c.key,a))
            return real(seed,group,profile,parent,c,a)
        trace = []
        def stream():
            for t,block in enumerate(self.blocks):
                self.assertEqual(len(trace),1+int(t>=9))
                yield block
        with patch.object(fy.fr.fa,'request',ask):
            rows,left = self.play(stream(),trace)
        cases,options = fy.fr.fk.inputs(448,'routine',self.parent,self.state)
        pool = cases+tuple(o.case for o in options)
        first = trace[0][1]
        plans = trace[1][1]
        early = fy.prices(pool,first)
        limit = rows['advance'][7]
        self.assertEqual(sum(PRICE[a] for a in first),limit-left)
        self.assertGreater(left,0)
        expected = []
        for name in fy.ARMS:
            initial = first if name!='advance' else plans['list']
            expected.extend(fy.prices(pool,initial).items())
        for name,plan in plans.items():
            final = fy.prices(pool,plan)
            self.assertTrue(early.items() <= final.items())
            expected.extend((k,a) for k,a in final.items() if k not in early)
            self.assertEqual(sum(map(PRICE.get,plan)),limit)
            self.assertEqual(sum(rows[name][:3]),640)
        self.assertEqual(requests,expected)
        other = []
        altered = self.blocks[:9]+((self.blocks[0][0],)*32,)*11
        self.play(altered,other)
        self.assertEqual(trace,other)

    def test_no_access_to_later_funding_before_its_arrival(self):
        earlier,later = [],[]
        self.play(self.blocks,earlier,6)
        self.play(self.blocks,later,14)
        self.assertEqual(earlier[0],later[0])
        self.assertEqual(earlier[1][1]['list'],later[1][1]['list'])
        self.assertNotEqual(earlier[1][1]['latest'],later[1][1]['latest'])
        for n in (False,0,20):
            with self.assertRaises(ValueError):
                self.play(self.blocks,[],n)

    def test_replay_needs_no_teacher_or_active_population(self):
        episodes = list(fy.fx.closed())[:2]
        with patch.object(fy.fr.fa,'current',side_effect=AssertionError), \
             patch.object(fy.fr.fa,'request',side_effect=AssertionError):
            real,control = Predictor.learn(episodes)
        self.assertNotEqual(real,control)
        w = Window(episodes[0][0])
        w.observe(0,episodes[0][1][0])
        self.assertAlmostEqual(sum(real.estimate(w)),1.)
        with self.assertRaises(ValueError):
            w.observe(0,episodes[0][1][0])
        with self.assertRaises(ValueError):
            Predictor.learn([])
        with self.assertRaises(ValueError):
            Predictor((float('nan'),)*15)
        with self.assertRaises(ValueError):
            Predictor((-1.,)*15).estimate(w)

    def test_only_a_detached_weight_vector_is_required(self):
        for head in self.predictors:
            b = head.pack()
            self.assertEqual(Predictor.unpack(b,pin(b)),head)
            self.assertNotIn(b'questions',b)
            with self.assertRaises(ValueError):
                Predictor.unpack(b,pin(b''))
            with self.assertRaises(ValueError):
                Predictor.unpack(b+b' ',pin(b+b' '))
        with self.assertRaises(ValueError):
            tranche((),(),(1.,),('keep',))

    def test_no_purchase_is_feasible_in_both_fx_counterexamples(self):
        # If cost is a ceiling, a zero-cost offer dominates each one-unit
        # supplement of the already paid five-unit bundle.
        from vibeweights.shared11ff import allocate
        from vibeweights.demand11fr import direct
        forecast = fy.fx.Forecast.unpack(fy.fx.FILE.read_bytes(),fy.fx.DIGEST)
        for seed in (536,555):
            parent,state,_ = fy.fr.fa.history('collapse',seed)
            cases,options = fy.fr.fk.inputs(seed,'kin',parent,state)
            offers = direct(*self.models[:2],cases,options)
            bound = forecast.bind(fy.fr.prior(state))
            topics = tuple(fy.fr.topic(o.case.key) for o in offers)
            actions,left = bound.plans(offers,topics,6)['learned']
            self.assertEqual(left,1)
            open_offers = tuple(o for o,a in zip(offers,actions) if not PRICE[a])
            self.assertEqual(allocate(open_offers,left),tuple(o.free for o in open_offers))
