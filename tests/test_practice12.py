import unittest

from vibeweights import practice12 as p, reason12 as r


class PracticeTests(unittest.TestCase):
    def test_equivalent_engines(self):
        cells = p.population({'linear':[2,-4,9,10]})[::17]
        probes = p.probes(4)
        self.assertEqual(p.simulate(cells,probes).tolist(),p._portable(cells,probes))

    def test_questions_only_and_progress(self):
        def confirm(a,b,guess):
            return str(int(a)*4+int(b)*2)==guess
        args = ({'linear':[0,4,2,0]}, [((1,2,1),9),((2,2,1),13)],confirm)
        first = p.practice(*args)
        second = p.practice(*args,portable=True)
        self.assertEqual(first,second)
        self.assertGreater(len(first['trace']),0)
        self.assertLessEqual(len(first['trace']),24)
        prev = first['count']
        seen = set()
        for row in first['trace']:
            self.assertLess(row['remaining'],prev)
            self.assertNotIn((row['a'],row['b']),seen)
            self.assertEqual(len(row['a']),3)
            seen.add((row['a'],row['b']))
            prev = row['remaining']
        final = first['trace'][-1]['cell']
        self.assertEqual(r.predict(final,'90000','6'),'360012')
        self.assertEqual(p.practice(*args,budget=2)['trace'],first['trace'][:2])

    def test_strict_marks_and_budget(self):
        with self.assertRaises(ValueError):
            p.practice(None,[],lambda *args:1)
        with self.assertRaises(ValueError):
            p.practice(None,[],lambda *args:True,budget=-1)
        self.assertEqual(p.practice(None,[],lambda *args:1,budget=0)['trace'],[])
