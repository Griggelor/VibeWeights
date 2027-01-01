"""Coverage, contamination and counterfactual checks on actual lessons."""
import unittest
import exams
import experiment as e
import fresh
from lessons import lessons
from vibeweights import practice12 as p


class SplitTests(unittest.TestCase):
    def test_questions(self):
        full = list(lessons())
        self.assertEqual(len(full),480)
        self.assertEqual(len({(op,k) for op,k,_ in full}),480)
        novel = set(fresh.new_pairs())
        self.assertEqual(len(novel),192)
        for seed in range(5):
            self.assertFalse(novel.intersection(p.probes(seed)))
        for op in e.OPS:
            pairs = {(a,b) for _,label,a,b,_ in exams.cases() if op==label}
            pairs |= {(b,a) for a,b in pairs}
            examples = {('12','23'),('81','49'),('94','21')}
            for key,tag,_ in full:
                if key!=op:
                    continue
                group,*x = tag.split('/')
                if group in ('whole','compare'):
                    self.assertNotIn(tuple(x),pairs|novel|examples)
                    examples.add(tuple(x))
            self.assertFalse(pairs.intersection(examples))

    def test_transfer_requires_coverage(self):
        question = next(exams.cases())
        with self.assertRaises(ValueError):
            e.measure([question[-1]]*648,[question]*648)
        with self.assertRaises(ValueError):
            e.measure([],[])

    def test_no_teacher_and_wrong_teacher(self):
        self.assertIsNone(e.whole([]))
        self.assertIsNone(e.local([]))
        # Deliberately swap the dominant operand of a different rule.
        rows = [((a,b),str(5*int(b)+2*int(a)),None)
                for op,key,_ in lessons() if op=='B' and key.startswith('whole/')
                for _,a,b in [key.split('/')]]
        other = e.whole(rows)
        self.assertEqual(e.cold([other,None],[('984','2')]),[['1978'],[None]])
        self.assertIsNone(e.whole(rows,'shift'))


if __name__=='__main__':
    unittest.main()
