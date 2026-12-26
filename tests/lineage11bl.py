"""Independent negative cases on the actual Studio materials, outside user's profile."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from studio11ay import Studio, ROOT
from continuity11bl import action, blocked
from vibeweights.continuity11bl import BASE, qualify


class Lineage(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.app = Studio(ROOT, Path(folder.name))

    def test_no_alias_inheritance_even_with_claimed_parent(self):
        a = self.app
        action(a, 'alias', text='Meine Rechteckregel', source=next(iter(a.model.work.known)))
        action(a, 'learn', steps=1)
        a.row['parent'] = BASE
        with self.assertRaisesRegex(ValueError, 'identische freie Fortsetzung'):
            action(a, 'qualify')
        blocked(a)

    def test_failed_controls_timeout_and_mutated_active_state(self):
        a = self.app
        action(a, 'learn', steps=2)
        with self.assertRaises(TimeoutError):
            qualify(a, seconds=0)
        blocked(a)
        with patch('vibeweights.continuity11bl.lab', return_value={'kind':'result','value':99}):
            with self.assertRaisesRegex(ValueError, 'Kontrollrechnung'):
                action(a, 'qualify')
        blocked(a)
        state = action(a, 'qualify')
        self.assertTrue(state['lab'])
        state['qualification']['token'] = 'out-of-process copy'
        self.assertTrue(a.state()['lab'])
        a.model.user['geändert'] = 'changed'
        with self.assertRaisesRegex(ValueError, 'Katalog'):
            action(a, 'chat', reader='lab', text='CHSH 45 Grad 1')
        blocked(a)

    def test_save_and_load_never_copy_the_session_grant(self):
        a = self.app
        first = action(a, 'learn', steps=1)
        action(a, 'qualify')
        action(a, 'save', label='zweiter Schlüssel')
        blocked(a)
        action(a, 'qualify')
        action(a, 'load', key=first['current'])
        blocked(a)


if __name__ == '__main__':
    unittest.main()
