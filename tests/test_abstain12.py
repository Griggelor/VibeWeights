import json
import unittest

from vibeweights import guard12 as g, compose12 as c


class ProtectionTests(unittest.TestCase):
    def setUp(self):
        self.rows = [(str(i),str(40-i),str(i*(40-i))) for i in range(10,25)]
        self.check = lambda a,b,y: str(int(a)*int(b))==y

    def test_refuse_and_detach(self):
        result = g.compose(self.rows,self.check,review=self.check,focused=True)
        self.assertEqual(result['status'],'accepted')
        self.assertEqual(c.predict(json.loads(json.dumps(result['cell'])),'131','9'),'1179')
        self.assertEqual(len(result['checks']),8)
        refused = g.compose(self.rows,self.check,review=lambda *q:False,focused=True)
        self.assertIsNone(refused['cell'])
        self.assertIsNotNone(refused['proposal'])
        self.assertEqual(refused['status'],'veto')
        self.assertEqual(len(refused['checks']),1)

    def test_no_training_leak(self):
        def fail(*args):
            self.fail('unexpected examiner call')
        with self.assertRaises(ValueError):
            g.screen(c.learn(self.rows),c.predict,fail,used=[('1','1000')])
        self.assertIsNone(g.compose(self.rows,fail,review=fail,budget=0)['cell'])
        with self.assertRaises(ValueError):
            c.search(self.rows,lambda *q:1)
        with self.assertRaises(ValueError):
            c.search(self.rows,fail,budget=True)
        with self.assertRaises(ValueError):
            c.search(self.rows,fail,active=False,focused=True)

    def test_late_change(self):
        def truncated(a,b,y):
            return str(int(a[-12:])+int(b[-12:]))==y
        session = g.teach(None,[],truncated,review=truncated)
        self.assertEqual(session['status'],'accepted')
        widths = {max(len(t['a']),len(t['b'])) for t in session['checks']}
        self.assertFalse(g.extend(session['cell'],13,widths,truncated))
        self.assertNotIn(13,widths)
        with self.assertRaises(ValueError):
            g.extend(session['cell'],13,widths,lambda *args:1)
        calls = []
        def approved(a,b,y):
            calls.append((a,b))
            return str(int(a)+int(b))==y
        self.assertTrue(g.extend(session['cell'],13,widths,approved))
        self.assertEqual(len(calls),3)
        self.assertTrue(all(max(map(len,q))==13 for q in calls))

    def test_input_order_and_conflicts(self):
        first = c.search(self.rows,self.check,focused=True)
        self.assertEqual(first,c.search(reversed(self.rows),self.check,focused=True))
        self.assertEqual(first,c.search(self.rows*2,self.check,focused=True))
        self.assertIsNone(c.search(self.rows+[('10','30','0')],self.check)['proposal'])
        self.assertFalse(c.valid(dict(expression=['mul',['add','a','b'],['add','b','a']],examples=8)))

    def test_reject_bad_prior_and_symmetric_samples(self):
        with self.assertRaises(ValueError):
            g.teach({'linear':[0,0,False,1]},[],self.check,review=self.check)
        rows = [(str(a),str(a),str(a)) for a in range(12,30)]
        proposed = c.learn(rows)
        self.assertIsNotNone(proposed)
        def minimum(x,y,z):
            return str(min(int(x),int(y)))==z
        self.assertEqual(g.screen(proposed,c.predict,minimum)[0],'veto')
