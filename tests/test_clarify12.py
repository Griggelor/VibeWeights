import unittest
from vibeweights import clarify12 as c, intent12 as l, explore12 as e


class ClarificationTests(unittest.TestCase):
    def setUp(self):
        self.bank = e.seed()+[['word','length',0],['number','value',0]]
        self.student = l.load(l.export(dict(bank=self.bank,bindings=[])))

    def test_blind_contrast_and_negative(self):
        for x,fn,index in [(('11','7'),lambda a,b:str(int(a)+int(b)),0),
                           (('fog','beam'),lambda a,b:a+b,2),
                           (('ab','c'),lambda a,b:a if len(a)>=len(b) else b,4)]:
            calls = []
            def example(p):
                calls.append(p)
                return fn(*p)
            def confirm(p,y):
                calls.append(p)
                return fn(*p)==y
            k = c.identify(self.bank,x,example,confirm)
            self.assertEqual(k,e.digest(self.bank[index]))
            self.assertEqual(len(set(calls)),2)
            self.assertNotIn(x,calls)
            for verdict in (False,None):
                self.assertIsNone(c.identify(self.bank,x,example,lambda *_:verdict))
            with self.assertRaises(ValueError):
                c.identify(self.bank,x,example,lambda *_:1)

    def test_missing_and_contradiction(self):
        for mode in ('fixed','serial','active','uniform'):
            for verdict in (None,False):
                k,trace = c.ask(self.student,'irrelevant',('2','3'),
                                lambda *_:verdict,policy=mode)
                self.assertIsNone(k)
                self.assertEqual(len({x for x,y,b in trace}),len(trace))
            with self.assertRaises(ValueError):
                c.ask(self.student,'x',('1','1'),lambda *_:'yes',policy=mode)

    def test_correct_binary_and_counter(self):
        for x,fn,idx in [(('2','3'),lambda a,b:str(int(a)*int(b)),1),
                         (('river','sea'),lambda a,b:b+a,3)]:
            k,trace = c.ask(self.student,'?',x,lambda p,y:y==fn(*p),policy='uniform',limit=6)
            self.assertEqual(k,e.digest(self.bank[idx]))
            self.assertNotIn(x,[p for p,_,_ in trace])
            self.assertGreaterEqual(sum(v for _,_,v in trace),2)

    def test_equality_changes_admission(self):
        rows = [(('ant','bee'),'bee'),(('river','ash'),'ash'),(('sun','moon'),'sun')]
        checks = [('raven','oak'),('fog','beam'),('tulip','ink'),('axe','river')]
        ties = [('cedar','birch'),('pink','blue')]
        def decide(pairs):
            b = l.Batch(self.bank)
            for ticket,(u,v),answer in b.begin('a','shorter',rows,pairs):
                b.reply(ticket,answer==(u if len(u)<=len(v) else v))
            return b.finish()['decisions']['a']['status']
        self.assertEqual(decide(checks),'new')
        self.assertEqual(decide(l.boundary_checks(self.bank,rows,checks,ties)),'open')
        with self.assertRaises(ValueError):
            l.boundary_checks(self.bank,rows,checks,[('cedar','elm'),ties[1]])
