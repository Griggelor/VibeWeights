import unittest

from scripts import value11fn as fn
from vibeweights.value11fn import choose, qualifies


class SequenceValue(unittest.TestCase):
    def test_return_against_continuation(self):
        x = [0.,.1,.2,.3]
        past = [[x,r] for r in (-3,1,1,1,0,20)]
        self.assertEqual(choose(x,past),dict(nearest=list(range(5)),action='none',estimate=0.))
        past[4][1] = 1
        self.assertEqual(choose(x,past)['action'],'subset')
        self.assertEqual(choose([0.,0.,.2,.3],past)['action'],'none')
        with self.assertRaises(ValueError):
            choose(x,past[:4])
        with self.assertRaises(ValueError):
            choose([0.,float('nan'),0.,1.],past)
        with self.assertRaises(ValueError):
            qualifies([])

    def test_read_only_selected_vectors(self):
        public,teacher,vectors,exam = fn.group(100)
        plan = fn.fd.inventory(public)
        self.assertEqual(fn.read(public,plan,None,'none'),({},0))
        values = {w:vectors[w] for w in plan['part']}
        regular,size = fn.read(public,plan,values,'subset')
        other,cost = fn.read(public,plan,values,'permuted')
        self.assertGreater(size,0)
        self.assertEqual(size,cost)
        self.assertCountEqual(regular.values(),other.values())
        self.assertLess(set(values),set(vectors))
        with self.assertRaises(ValueError):
            fn.freeze(dict(public,exam=exam),{})

    def test_frozen_and_restarted(self):
        public,teacher,vectors,exam = fn.group(100)
        self.assertFalse(set(public['pool']['offers']) & {r[0] for r in exam['reserve']})
        history = {b:[[[0.,0.,0.,0.],1]]*5 for b in fn.ek.LIMITS}
        plan = fn.freeze(public,history)
        plan['budgets']['bits']['decision']['action'] = 'none'
        with self.assertRaisesRegex(ValueError,'changed decision'):
            fn.teach(public,teacher,vectors,plan,history)
        result = fn.cohort([100],history)[0]['budgets']
        for budget,row in result.items():
            self.assertEqual(row['chosen'],row['subset'])
            self.assertEqual(row['none']['received'],row['chosen']['received'])
            self.assertEqual(row['none']['sent'],row['chosen']['sent'])
            self.assertEqual(row['none']['vector_bytes'],0)
            self.assertEqual(len(row['chosen']['solved']),row['chosen']['right'])
        self.assertEqual(result['bits']['chosen']['calls'],13)
        self.assertEqual(result['calls']['chosen']['calls'],12)
