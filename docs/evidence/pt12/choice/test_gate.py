import unittest
import gate
from vibeweights import growth12 as g


class AdmissionTests(unittest.TestCase):
    def setUp(self):
        domain = [format(i*13%64,'06b') for i in range(64)]
        self.keys = domain[:32]
        self.student = gate.c.Student(self.keys[:24],self.keys[24:])
        def truth(x):
            return int(x[1]!=x[3])
        outcome = self.student.visit('signal',lambda x:13*truth(x)+150,truth,policy='all',budget=2)
        self.assertEqual(outcome['outcome'],'adopt')
        self.original = self.student.head
        live = self.student._live()
        self.local = gate.c._head(self.student._weights[gate.c._best(live,self.student._prior)])

    def test_confirm_on_independent_probe(self):
        seen = self.student.labels
        def ask(x):
            self.assertNotIn(x,seen)
            self.assertNotEqual(g.infer(self.original,x),g.infer(self.local,x))
            return g.infer(self.original,x)
        self.assertEqual(gate._separate(self.student,ask,True),'confirmed')
        self.assertEqual(self.student.head,self.original)
        self.assertEqual(len(self.student.labels),len(seen)+1)

    def test_refute(self):
        self.assertEqual(gate._separate(self.student,lambda x:g.infer(self.local,x),True),'refuted')
        self.assertEqual(self.student.head,self.local)
        self.assertEqual(self.student.origin,'self')

    def test_no_budget(self):
        self.assertEqual(gate._separate(self.student,self.fail,False),'local')
        self.assertEqual(self.student.head,self.local)

    def test_missing(self):
        self.assertEqual(gate._separate(self.student,lambda x:None,True),'missing')
        self.assertEqual(self.student.head,self.local)

    def test_invalid_budget(self):
        with self.assertRaises(ValueError):
            gate.learn(self.keys[:24],self.keys[24:],list('abcd'),self.fail,self.fail,limit=9)
