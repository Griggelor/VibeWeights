import unittest
from tempo import Timer


class TimingTests(unittest.TestCase):
    def test_return_and_reset(self):
        for mode,expected in [('late',[20,40,60]),('half',[10,30,50]),
                              ('reserve',[1,40,60]),('pressure',[7,40,44])]:
            t = Timer(mode)
            triggers = []
            for n in range(1,61):
                x = (100 if n in (1,3,5,7) else 7,135 if n>40 else 9)
                if t.observe(x):
                    triggers.append(n)
            self.assertEqual(triggers,expected)
            self.assertEqual(t.reach,135)

    def test_bad_input_does_not_consume_clock(self):
        with self.assertRaises(ValueError):
            Timer('oracle')
        t = Timer('pressure')
        for p in [(0,2),(True,9),('8',3)]:
            with self.assertRaises(ValueError):
                t.observe(p)
        self.assertEqual(t.count,0)
