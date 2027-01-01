"""Direct prefix calculation independent of the pending-feedback queue."""
from itertools import product
import json
from pathlib import Path
import unittest
import feedback as fb


def prefix(values,rule,delay,price):
    tested,steps = [],[]
    dead = False
    for t in range(11):
        score = sum(values[j][0]-price*values[j][1] for j in tested
                    if delay is not None and j+delay<t)
        if rule=='stop' and score<0:
            dead = True
        on = not dead and score>=int(rule=='strict')
        if t!=10 and not dead and (on or rule in ('always','strict') or
                                   (rule=='probe' and t in (3,6,9))):
            tested.append(t)
        steps.append(('latest' if on else 'own',12 if t in tested else 0))
    return steps


class FeedbackTests(unittest.TestCase):
    def test_all_binary_prefixes(self):
        for values in product(((1,0),(0,1)),repeat=7):
            values += ((0,0),)*3
            for rule,d,p in product(fb.ROUTES,(0,2,None),(1,4)):
                actual = fb.schedule('latest',rule,d,p,lambda i,k:values[i])
                self.assertEqual(list(actual),prefix(values,rule,d,p))

    def test_no_source_or_missing_feedback(self):
        for rule in fb.ROUTES:
            for d in (0,2,None):
                self.assertEqual(list(fb.schedule('own',rule,d,1,self.fail)),[('own',0)]*11)
            list(fb.schedule('latest',rule,None,1,self.fail))

    def test_no_early_feedback_or_unpaid_probe(self):
        consumed = []
        def read(j,k):
            self.assertEqual(k,'latest')
            consumed.append(j)
            return (0,1) if j==0 else (1,0)
        flow = fb.schedule('latest','probe',0,1,read)
        self.assertEqual(next(flow),('latest',12))
        self.assertFalse(consumed)
        self.assertEqual([next(flow) for _ in range(3)],[('own',0),('own',0),('own',12)])
        self.assertEqual(consumed,[0])
        self.assertEqual(next(flow),('latest',12))
        self.assertEqual(consumed,[0,3])

    def test_every_offer_against_prefix(self):
        rows = fb.report.audit(json.loads((fb.HERE/'lv.json').read_bytes()),'lv')
        for key,p in [('learn',1),('safe',4)]:
            for d in (0,2,None):
                view,cost = fb.replay(rows,key,d,p)
                for rule in fb.ROUTES:
                    extra = 0
                    for i in range(0,len(rows),11):
                        k = rows[i]['choice'][key]
                        values = [r['arms'][k]['later'][1:] for r in rows[i:i+10]]
                        for t,(use,c) in enumerate(prefix(values,rule,d,p)):
                            self.assertEqual(view[i+t]['choice'][rule],k if use=='latest' else 'own')
                            extra += c if k!='own' else 0
                    self.assertEqual(extra,cost[rule])

    def test_fixed_duration_endpoints(self):
        for trial in fb.study():
            for s in ('later','fixed'):
                c = trial[s]['controls']
                self.assertEqual(c['until0'],0)
                self.assertEqual(c['until10'],c[trial['key']])
                if trial['delay'] is None:
                    self.assertEqual(trial[s]['routes']['probe']['score'],c['until10'])


if __name__ == '__main__':
    unittest.main()
