"""Integration with the full Studio fixture. Run with PYTHONPATH=src:scripts."""
import json
import math
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from studio11ay import ROOT, Studio, seal


class StudioReview(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.directory = Path(tmp.name)
        self.app = Studio(ROOT, self.directory)

    def send(self, op, **args):
        return self.app.handle({'op': op, 'current': self.app.current, **args})

    def ask(self, text):
        return self.send('chat', reader='questions', text=text)

    def files(self):
        return {p.name: p.read_bytes() for p in self.directory.iterdir()}

    def test_lab_preserves_units(self):
        for text, value in [('Messnotiz X Plus 5 % | 1 0 0', .95),
                            ('Bell-Wert für Werner-Mischung 45 Grad 1', math.sqrt(8)),
                            ('Bell-Wert für Werner-Mischung 0.25 1', math.sqrt(8))]:
            with self.subTest(text=text):
                result = self.send('chat', reader='lab', text=text)
                self.assertEqual((result['kind'], result['reader']), ('result', 'lab'))
                self.assertAlmostEqual(result['value'], value, delta=.0001)

    def test_lab_keeps_arithmetic_words(self):
        for text, value in [('Wie viel ist 2 plus 3?', 5), ('8 geteilt durch 4', 2)]:
            with self.subTest(text=text):
                result = self.send('chat', reader='lab', text=text)
                self.assertEqual(result['kind'], 'result')
                self.assertAlmostEqual(result['value'], value, delta=.0001)

    def test_lab_rejects_conflicts_even_with_confirmation(self):
        notes = ['Q Plus 5 %', 'W oder X Plus 5 %', 'X Plus 5 kg %',
                 'X Plus 10 % mit unbekannter Achse Q', 'X Plus -10 %',
                 'X Plus −10 %', 'X Plus - 10 %', 'X Plus 10‰ %', 'X Plus ±10 %',
                 'X Plus 10 %²', 'X Plus 5 % kg']
        cases = [('Messnotiz ' + desc + ' | 1 0 0', None) for desc in notes]
        cases += [('Bell-Wert für Werner-Mischung ' + values, 45)
                  for values in ('0.3 kg 0.8', '0.3 m/s 0.8', '0.3 ° 0.8 °', '45 Grad 0.8 €')]
        cases += [('Varianz von Pauli A 0.5 0.5', 47),
                  ('Plus-Ausgang der Q-Messung 0.25 0.5', 38)]
        for text, slot in cases:
            for confirm in ([None] if slot is None else [None, slot]):
                with self.subTest(text=text, confirm=confirm):
                    try:
                        result = self.send('chat', reader='lab', text=text, confirm=confirm)
                    except ValueError:
                        continue
                    self.assertIn(result['kind'], ('unknown', 'missing'))
                    self.assertNotIn('value', result)

    def test_stale_requests_neither_switch_nor_publish_nor_revoke(self):
        original = self.app.current
        self.ask('Messnotiz X Plus 10 % | 1 0 0')
        self.ask('Merken')
        # Equal model contents, different snapshot identities.
        active = self.send('save', label='zweiter Stand')['current']
        self.assertNotEqual(original, active)
        for request in [dict(op='chat', reader='questions', text='Widerruf'),
                        dict(op='load', key=original), dict(op='save', label='falsch'),
                        dict(op='learn', steps=1)]:
            with self.subTest(op=request['op']):
                self.send('load', key=active)
                self.ask('Messnotiz X Plus 10 % | 1 0 0')
                self.ask('Merken')
                before = self.files()
                with self.assertRaises(ValueError):
                    self.send(current=original, **request)
                self.assertEqual(self.app.current, active)
                self.assertEqual(self.files(), before)
                self.assertEqual(self.ask('Öffnen')['value'], .9)

    def test_failed_training_keeps_unsaved_dialog(self):
        for target in ['studio11ay.shutil.copyfileobj', 'studio11ay.save_json']:
            with self.subTest(target=target):
                result = self.ask('Antworte als JSON. Messnotiz Plus 10 % | 1 0 0')
                self.assertEqual(result['field'], 'achse')
                identity = self.app.current, self.app.row['token']
                before = self.files()
                with patch(target, side_effect=OSError('review interruption')):
                    with self.assertRaisesRegex(OSError, 'review interruption'):
                        self.send('learn', steps=1)
                self.assertEqual((self.app.current, seal(*self.app.model.export())), identity)
                self.assertEqual(self.files(), before)
                self.assertEqual(json.loads(self.ask('Angabe achse X')['reply']), {'answer': .9})

    def test_failed_training_does_not_depend_on_rereading_original(self):
        key = self.send('save', label='Prüfkopie')['current']
        expected = self.app.row['token']
        source = self.directory / (key + '.npz')
        before = self.files()

        def unavailable(*args, **kwargs):
            # Simulate storage disappearing *after* learning, inside the write.
            source.rename(source.with_suffix('.offline'))
            raise OSError('storage unavailable')

        with patch('studio11ay.shutil.copyfileobj', side_effect=unavailable) as interrupted:
            with self.assertRaises(OSError):
                self.send('learn', steps=1)
        interrupted.assert_called_once()
        self.assertEqual(self.app.current, key)
        self.assertEqual(self.app.row['token'], expected)
        self.assertEqual(seal(*self.app.model.export()), expected)
        source.with_suffix('.offline').rename(source)
        self.assertEqual(self.files(), before)
        self.assertEqual(self.send('load', key=key)['row']['token'], expected)

    def test_metadata_must_match_restored_plan(self):
        original = self.app.current
        key = self.send('save', label='Prüfkopie')['current']
        self.send('load', key=original)
        path = self.directory / (key + '.json')
        row = json.loads(path.read_bytes())
        for change in (dict(step=-123), dict(mode='bad')):
            with self.subTest(change=change):
                self.send('load', key=original)
                path.write_text(json.dumps({**row, **change}), encoding='utf-8')
                with self.assertRaises(ValueError):
                    self.send('load', key=key)
                self.assertEqual(self.app.current, original)
        path.write_text(json.dumps(row), encoding='utf-8')
        self.assertEqual(self.send('load', key=key)['current'], key)


if __name__ == '__main__':
    unittest.main()
