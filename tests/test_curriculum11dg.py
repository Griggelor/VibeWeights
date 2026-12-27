from hashlib import sha256
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from vibeweights.curriculum11dg import Curriculum, Offer
import curriculum11dg as lab


class Inquiry(unittest.TestCase):
    def setUp(self):
        self.parent = Curriculum([('Ann helps Bo', 'Ann', 'helps', 'Bo')])
        self.unresolved = Offer('The one who hugs Ben is Liz', ('Liz', 'Ben'))
        self.pool = (self.unresolved, Offer('Ben holds Liz', ('Liz', 'Ben')))

    def test_selected_answer_and_reversed_counterexample(self):
        parent = self.parent
        self.assertEqual(parent.ask(self.pool), self.unresolved)
        for actor, other in [('Liz', 'Ben'), ('Ben', 'Liz')]:
            new = parent.revise(self.unresolved, (actor, 'hugs', other), self.pool)
            value = new.model.discover('The one who hugs Ben is Liz', ('Ben', 'Liz'))
            self.assertEqual(value, (actor, 'hugs', other))
        self.assertIsNone(parent.model.discover(self.unresolved.text, self.unresolved.names))
        with self.assertRaises(ValueError):
            parent.revise(self.pool[1], ('Liz', 'holds', 'Ben'), self.pool)
        with self.assertRaises(ValueError):
            parent.revise(self.unresolved, ('Liz', 'likes', 'Ben'), self.pool)

    def test_no_annotations_leak_into_selection(self):
        for text in ['Mia  visits Eli', 'Mia visits Eli Mia', 'Mia visits Eli!']:
            with self.assertRaises(ValueError):
                Offer(text, ('Mia', 'Eli'))
        with self.assertRaises(ValueError):
            self.parent.ask(self.pool+self.pool)
        self.assertIsNone(self.parent.ask(self.pool[1:]))
        self.assertIsNone(self.parent.ask(()))

    def test_scoped_removal_and_no_restart_training(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)/'roles'
            lab.fit(root)
            pins = lab.parse_json((root/'index.json').read_bytes())['files']
            with patch.object(lab.RoleReader, 'fit', side_effect=AssertionError):
                readers = {k: lab.RoleReader.load(root/(k+'.vw'), v) for k, v in pins.items()}
                self.assertEqual(readers['only0'], readers['one'])
                self.assertNotEqual(readers['only1'], readers['one'])
                self.assertEqual(sum(k.startswith('random') for k in readers), 28)
                self.assertEqual(sha256(readers['base'].pack()).hexdigest(), pins['base'])
                prev = lab.readings(readers['base'], lab.lab.holdout)
                self.assertEqual(lab.compare(readers['chosen'], prev)['old_lost'], 0)
