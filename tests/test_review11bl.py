"""PT11BL independent negative controls, no Studio training data needed."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from studio11ay import ROOT, Studio
import study11bc
from vibeweights.access11bc import diagnose
from vibeweights.questions11bc import Frame


class Review(unittest.TestCase):
    def test_boolean_is_not_a_measurement(self):
        for style, rendered in [('plain', 'True'), ('brief', 'True'), ('json', '{"answer":true}')]:
            with self.subTest(style=style):
                self.assertIs(diagnose(value=True, rendered=rendered, style=style)['output'], False)

    def test_study_does_not_count_an_injected_boolean(self):
        frame = Frame('fahrt', dict(zeit=1, tempo=1, halt='nie'))
        scene = ('Fahrt zeit 1 s, tempo 1 m/s, halt nie', frame, frame.facts, 'complete')
        model = (None, {'reader': {}}, None, None)
        for value, expected in [(1, 1), (True, 0)]:
            with self.subTest(value=value):
                reply = dict(kind='result', value=value, reply=str(value))
                with patch.object(study11bc, 'decide', return_value=reply) as intercepted:
                    counts, pairs = study11bc.evaluate([(scene, {None})], 'learned', model)
                intercepted.assert_called_once()
                self.assertEqual((counts['correct'], pairs), (expected, [expected]))

    def test_saved_note_has_strict_schema(self):
        with tempfile.TemporaryDirectory() as td:
            app = Studio(ROOT, Path(td), questions_only=True)

            def chat(text):
                return app.handle(dict(op='chat', reader='questions', text=text))

            self.assertEqual(chat('Messnotiz X Plus 10 % | 1 0 0')['value'], .9)
            chat('Merken')
            path = Path(td) / 'notiz11bc.json'
            original = path.read_bytes()
            for change in (dict(version=True), dict(version=1.0), dict(extra='unbekannt')):
                with self.subTest(change=change):
                    corrupted = json.dumps({**json.loads(original), **change}).encode()
                    path.write_bytes(corrupted)
                    with self.assertRaises(ValueError):
                        chat('Öffnen')
                    with self.assertRaises(ValueError):
                        chat('Merken')
                    self.assertEqual(path.read_bytes(), corrupted)
            path.write_bytes(original)
            self.assertEqual(chat('Öffnen')['value'], .9)


if __name__ == '__main__':
    unittest.main()
