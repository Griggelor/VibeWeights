"""Known-good private heads must survive a weaker incoming source."""
import unittest
from vibeweights import choice12 as c, growth12 as g


class Retention(unittest.TestCase):
    def test_strong_prior_then_different_or_constant_source(self):
        domain = [format(i*13%64,'06b') for i in range(64)]
        teach,extra = domain[:24],domain[24:32]
        for j in range(6):
            def truth(x):
                return int(x[j])
            trusted = dict(kind='linear',weights=[int(i==j) for i in range(6)],bias=0)
            model = c.Student(teach,extra,incumbent=trusted)
            for name,signal in [('offset',lambda x:90+int(x[j-1])),
                                ('noise',lambda x:int(x,2)%13),
                                ('flat',lambda x:10)]:
                event = model.visit(name,signal,truth,policy='all')
                self.assertEqual(event['outcome'],'keep')
                self.assertEqual(event['origin'],'self')
                self.assertEqual(model.head,trusted)
                model = c.Student.load(model.dump(),teach,extra)
                self.assertEqual([g.infer(model.head,x) for x in domain],list(map(truth,domain)))

    def test_order_and_names_do_not_change_shop_prediction(self):
        keys = [format(i*11%64,'06b') for i in range(32)]
        def truth(x):
            return int(x[2]!=x[1])
        def run(order):
            model = c.Student(keys[:24],keys[24:])
            model.visit('self',None,truth,budget=4)
            names = {str(i):p for i,p in enumerate(order)}
            out,events = c.shop(model,names,lambda k,x:int(x[names[k]]),truth,refinements=3)
            return out.head,[(e['reads'],e['questions'],e['outcome']) for e in events]
        self.assertEqual(run([1,2,3,4]),run([4,3,2,1]))
