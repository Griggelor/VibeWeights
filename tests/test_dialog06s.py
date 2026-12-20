import unittest
from vibeweights.dialog06s import Dialog
from vibeweights.lesson_de import Lesson


class FakeEngine:
    def __init__(self):
        self.rev = 'v1'
        self.calls = []
        self.reject = False

    def version(self):
        return self.rev

    def identify(self, text):
        questions = {
            'frage eins?': (1, Lesson('ask', 'WeltA', 'sign', 'PaketA')),
            'frage zwei?': (1, Lesson('ask', 'WeltB', 'sign', 'PaketB')),
            'gleiche welt?': (1, Lesson('ask', 'WeltA', 'sign', 'PaketB')),
            'gleicher schlüssel?': (1, Lesson('ask', 'WeltB', 'sign', 'PaketA')),
            'andere form?': (2, Lesson('ask', 'WeltB', 'sign', 'PaketB')),
            'keine frage?': (1, Lesson('teach', 'WeltA', 'sign', 'PaketA')),
        }
        if text not in questions:
            raise ValueError
        return questions[text]

    def check(self, text, value):
        self.calls.append(('check', text, value))
        return value == 'Wolke'

    def _write(self, *args):
        self.calls.append(args)
        if self.reject:
            raise ValueError
        return 7

    def local(self, *args): return self._write('local', *args)
    def topic(self, *args): return self._write('topic', *args)
    def withdraw(self, *args): return self._write('withdraw', *args)
    def preview(self, event):
        if event != 3:
            raise ValueError
        return 'Ereignis 3 betrifft einen Fall.'


class TestDialog(unittest.TestCase):
    def setUp(self):
        self.engine = FakeEngine()
        self.dialog = Dialog(self.engine)

    def send(self, *lines):
        return [self.dialog.reply(line) for line in lines]

    def test_local_requires_explicit_scope_and_confirmation(self):
        answers = self.send('  FRAGE eins?  ', 'Richtig ist Wolke.', 'Nur dieser Fall')
        self.assertIn('ganze Frageform', answers[1])
        self.assertIn('Ja oder Nein', answers[2])
        self.assertEqual(self.engine.calls, [])
        self.assertEqual(self.dialog.reply('Ja'), 'Änderung ausgeführt. Ereignis 7.')
        self.assertEqual(self.engine.calls, [('local', 'frage eins?', 'Wolke', 'v1')])

    def test_topic_needs_second_case_and_confirmation(self):
        answers = self.send('Frage eins?', 'Richtig ist Wolke.', 'Ganze Frageform',
                            'Frage zwei?', 'Richtig ist Schiff.')
        self.assertIn('größere Reichweite', answers[-1])
        self.assertIn('unabhängige Gegenprüfung', answers[-1])
        self.assertEqual(self.engine.calls, [])
        self.dialog.reply('Ja')
        self.assertEqual(self.engine.calls, [('topic', [('frage eins?', 'Wolke'),
                                                        ('frage zwei?', 'Schiff')], 'v1')])

    def test_invalid_second_cases_discard(self):
        for q in ('Frage eins?', 'Gleiche Welt?', 'Gleicher Schlüssel?', 'Andere Form?'):
            self.send('Frage eins?', 'Richtig ist Wolke.', 'Ganze Frageform')
            self.assertIn('verworfen', self.dialog.reply(q))
        self.assertEqual(self.engine.calls, [])

    def test_check_is_read_only(self):
        self.send('Prüfe Frage eins?')
        self.assertEqual(self.dialog.reply('Richtig ist Wolke.'), 'Prüfung bestanden.')
        self.send('Prüfe Frage eins?')
        self.assertEqual(self.dialog.reply('Richtig ist Schiff.'), 'Prüfung nicht bestanden.')
        self.assertTrue(all(call[0] == 'check' for call in self.engine.calls))

    def test_withdraw_preview_and_confirmation(self):
        self.assertIn('Ereignis 3', self.dialog.reply('Widerrufe 3'))
        self.assertEqual(self.engine.calls, [])
        self.assertIn('Ereignis 7', self.dialog.reply('Ja'))
        self.assertEqual(self.engine.calls, [('withdraw', 3, 'v1')])
        self.assertIn('verworfen', self.dialog.reply('Widerrufe 4'))

    def test_cancel_invalid_or_stale_never_write(self):
        for answer in ('Nein', 'Abbruch', 'vielleicht', 'Ja\nNein'):
            self.send('Frage eins?', 'Richtig ist Wolke.', 'Nur dieser Fall')
            self.dialog.reply(answer)
            self.assertEqual(self.engine.calls, [])
        self.send('Frage eins?', 'Richtig ist Wolke.', 'Nur dieser Fall')
        self.engine.rev = 'v2'
        self.assertIn('Stand hat sich geändert', self.dialog.reply('Ja'))
        self.assertEqual(self.engine.calls, [])

    def test_rejection_and_invalid_input(self):
        for bad in ('Keine Frage?', 'Frage eins', 'Widerrufe 0', ''):
            self.assertIn('verworfen', self.dialog.reply(bad))
        self.send('Frage eins?')
        self.assertIn('verworfen', self.dialog.reply('Richtig ist nicht.'))
        self.engine.reject = True
        self.send('Frage eins?', 'Richtig ist Wolke.', 'Nur dieser Fall')
        self.assertIn('abgelehnt', self.dialog.reply('Ja'))


if __name__ == '__main__':
    unittest.main()
