from dataclasses import replace
import unittest

from vibeweights.demand11eo import Workshop
from vibeweights.experts11el import Council
from vibeweights.world11eh import Router, School


def empty():
    r = Router.fit([('wave sea', 'bay'), ('wave wet', 'bay'),
                    ('hill sky', 'land'), ('hill high', 'land')])
    return Workshop.empty(School('quiz', r, ('carpenter','doctor'), ('circle','square'), ('x','y')))


class Growth(unittest.TestCase):
    def test_dynamic_lifetime_and_sibling(self):
        original = empty()
        tasks = [('hill', 'square'), ('wave', 'circle'), ('wave wet', 'circle'),
                 ('hill wave', 'circle'), ('never wave','circle'), ('valley', 'square')]
        a, need, blocked = original.lesson('quiz', tasks, 'x', 1, lambda *args: 'doctor')
        self.assertEqual((need.world, need.cue, need.count), ('bay', 'circle', 2))
        self.assertEqual(blocked, dict(operator=1, conflict=1, unknown=1))
        self.assertEqual(a.council.wiring, (('bay','bay'),))
        b, *_ = a.lesson('quiz', tasks, 'x', 1, lambda *args: 'carpenter')
        self.assertEqual(len(b.council.wiring), 2)
        c = b.revise(b.pin, 'quiz', 'bay', 'y', 'circle', 1, 'carpenter')
        self.assertEqual(c.council.wiring, (('land','land'),))
        self.assertEqual(c.council.heads[0], b.council.heads[1])
        d = c.revise(c.pin, 'quiz', 'bay', 'y', 'circle', 2, None)
        self.assertEqual(d.council.heads, b.council.heads)
        self.assertNotEqual(b.pin, d.pin)
        self.assertEqual(original.council.heads, ())
        self.assertEqual(d.lesson('quiz', tasks, 'x', 3, lambda *_: self.fail())[0], d)
        with self.assertRaises(ValueError):
            d.revise(b.pin, 'quiz', 'bay', 'x', 'circle', 3, 'doctor')

    def test_snapshot_and_disagreement(self):
        w = empty()
        with self.assertRaises(ValueError):
            Workshop(w.council.install('land'))
        for i, cue in enumerate(('circle','square')):
            w = w.revise(w.pin, 'quiz', 'land', 'x', cue, 1, 'doctor')
        w = w.revise(w.pin, 'quiz', 'land', 'y', 'circle', 1, 'carpenter')
        restored = Workshop(Council.unpack(w.council.pack(), w.pin))
        self.assertEqual(restored.council.wiring, (('land','land'),))
        self.assertEqual(restored.survey('quiz', [('hill','circle'),('hill','square')])[0][0].cue,
                         'circle')
        self.assertIsNone(restored.council.ask('quiz','hill','circle','carpenter','doctor').answer)

    def test_bad_request_cannot_spend_call(self):
        s = empty()
        for requests in (['xy'], [('hill','bad')], [('hill','square'),(None,1)]):
            with self.assertRaises(ValueError):
                s.lesson('quiz', requests, 'x', 1, lambda *_: self.fail())
        for teacher, revision, choose in [('z',1,None), ('x',False,None),
                                          ('x',1,lambda ns: replace(ns[0]))]:
            with self.assertRaises(ValueError):
                s.lesson('quiz', [('hill','square')], teacher, revision,
                         lambda *_: self.fail(), select=choose)
        with self.assertRaises(ValueError):
            s.survey('other', [])
