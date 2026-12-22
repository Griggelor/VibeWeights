import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import unittest

from scripts import trial_probes11o as trial
from scripts.tasks11o import training
from vibeweights.curriculum11n import vocabulary
from vibeweights.questions11o import probe
from vibeweights.routes11o import Routes, raw, read


class QuestionTests(unittest.TestCase):
    def setUp(self):
        meanings = vocabulary(1701)
        lessons = training(1790, meanings)
        self.routes = Routes()
        self.routes.model.fit([(raw(read(t, meanings)), a, b) for t, a, b in lessons[0]])
        for t, a, b in lessons[-1]:
            self.routes.observe(read(t, meanings), (a, b))
        self.offers = trial.episodes(1790, offers=True)

    def test_blind_offers_are_not_answered(self):
        state = self.routes.state()
        for active in (True, False):
            paid = []
            def answer(i):
                paid.append(i)
                return trial.truth(self.offers[i], 'current')
            report = probe(self.routes, self.offers, answer, range(64), active=active)
            self.assertEqual(len(set(paid)), 2)
            self.assertEqual(paid, [j for j, labels in report['history']])
            self.assertEqual(self.routes.state(), state)
        with self.assertRaises(ValueError):
            probe(self.routes, self.offers, answer, [0]*64)

    def test_worlds_match_chains_but_can_disagree(self):
        ep = ({'a': 4, 'b': 7, 'c': 1}, [('a', 'b', 3, 1, 3), ('b', 'c', 9, 1, 1)], 2)
        self.assertEqual({trial.truth(ep, w) for w in trial.WORLDS}, {(1, 1)})
        self.assertTrue(any(len({trial.truth(x, w) for w in trial.WORLDS}) == 2 for x in self.offers))
