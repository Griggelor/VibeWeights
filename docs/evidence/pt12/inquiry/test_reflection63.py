"""Analogy checks independent of the validation labels."""
import unittest
from itertools import permutations
import reflection63 as r


class ReflectionTest(unittest.TestCase):
    def test_move_each_connection(self):
        for kind,n in [('hidden',21),('linear',6)]:
            source = dict(kind=kind,bias=-2,weights=list(range(1,n+1)))
            for order in permutations(range(6)):
                head = r.rename(source,order)
                # Reconstruct the coefficients from a separately permuted input.
                for word in ('011010','111000','101011','101111','000001','000000'):
                    mapped = ''.join(word[i] for i in order)
                    self.assertEqual(r.z.h.score(source,mapped),r.z.h.score(head,word))

    def test_unrelated_axes_do_not_require_new_labels(self):
        source = dict(kind='linear',bias=-1,weights=[1,1,0,0,0,0])
        bank = list(r.variants([source],'analogy'))
        self.assertEqual(len(bank),15)
        words = [f'{n:06b}' for n in range(64)]
        lesson = {x:int(x[1]==x[4]=='1') for x in words if x[3]=='0'}
        head,_,_ = r.closest(bank,lesson)
        for word in words:
            self.assertEqual(r.g.infer(head,word),int(word[1]==word[4]=='1'))
        self.assertEqual(source['weights'],[1,1,0,0,0,0])

    def test_invalid_map(self):
        with self.assertRaises(ValueError):
            r.rename(dict(kind='linear',bias=0,weights=[1]*6),(0,1,2,3,4,4))
