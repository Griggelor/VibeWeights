import unittest
from review import c,g,review


class ReviewTests(unittest.TestCase):
    def setUp(self):
        domain = [format(i*13%64,'06b') for i in range(64)]
        self.keys = domain[:32]
        self.pupil = c.Student(domain[:24],domain[24:32])
        self.pupil.visit('self',None,self.judge,budget=4)

    @staticmethod
    def judge(x):
        return int(x[0]!=x[2])

    def test_keep_and_no_mutation_on_missing(self):
        original = self.pupil.dump()
        self.assertEqual(review(self.pupil,self.fail,budget=0)['head'],self.pupil.head)
        r = review(self.pupil,lambda x:None)
        self.assertEqual(r['status'],'missing')
        self.assertEqual(r['head'],self.pupil.head)
        with self.assertRaises(ValueError):
            review(self.pupil,lambda x:True)
        self.assertEqual(original,self.pupil.dump())

    def test_preserve_constraints_on_expansion(self):
        for expand in (False,True):
            before = self.pupil.dump()
            r = review(self.pupil,self.judge,expand=expand)
            self.assertEqual(before,self.pupil.dump())
            self.assertTrue(set(r['checks']).issubset(self.keys))
            self.assertFalse(set(self.pupil.labels)&set(r['checks']))
            self.assertLessEqual(len(r['checks']),4)
            self.assertEqual(len(set(r['checks'])),len(r['checks']))
            for x in [*r['checks'],*self.pupil.labels]:
                self.assertEqual(g.infer(r['head'],x),self.judge(x))
