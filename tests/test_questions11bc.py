import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from study11bc import OUT, parent, policy, resolvable, verify_request
from studio11ay import ROOT, Studio
from vibeweights.questions11bc import (Frame, candidates, decide, parse_task, read_policy,
                                       select)


class Questions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.child, cls.lesson, cls.anchor = parent()
        cls.reader = cls.lesson['reader']
        cls.weights = read_policy(OUT / 'policy.json', cls.anchor)

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.app = Studio(ROOT, self.folder, questions_only=True)

    def send(self, text):
        return self.app.handle(dict(op='chat', reader='questions', text=text))

    def test_controlled_source_and_no_network(self):
        with patch('socket.socket', side_effect=AssertionError):
            for text, key, src in [('Versand Porto 4 €, Freigrenze 30 €', 'warenwert', 'nutzer'),
                                   ('Versand Warenwert 25 €, Porto 4 €', 'freigrenze', 'fachregel')]:
                r = self.send(text)
                self.assertEqual((r['field'], r['to']), (key, src))
            self.assertEqual(self.send('Versand Warenwert 25 €, Porto 4 €, Freigrenze 30 €')['value'], 4)
            self.assertEqual(self.send('Korrektur freigrenze 25 €')['value'], 0)
            self.assertEqual(self.send('Korrektur warenwert 24 €')['value'], 4)
            self.assertEqual(self.send('Versand Warenwert 31 €, Freigrenze 30 €')['value'], 0)
            self.assertFalse(list(self.folder.iterdir()))

    def test_clarify_intervene_retract(self):
        question = 'Wie weit fährt der Wagen in 3 Sekunden ohne Halt?'
        self.assertEqual(self.send(question)['field'], 'tempo')
        with self.assertRaises(ValueError):
            self.send('Angabe halt 2 s')
        self.assertEqual(self.send('Angabe tempo 2 m/s')['value'], 6)
        self.assertEqual(self.send(question)['kind'], 'missing')
        self.assertEqual(self.send('Angabe tempo 4 m/s')['value'], 12)
        self.assertEqual(self.send('Korrektur tempo 2 m/s')['value'], 6)
        self.assertEqual(self.send('Korrektur halt 1 s')['value'], 2)
        self.assertEqual(self.send('Fahrt tempo 2 m/s, zeit 3 s, halt 9 s')['value'], 6)
        self.assertEqual(self.send('Korrektur halt 8 s')['value'], 6)
        r = self.send('Wie weit fährt der Wagen in 3 Sekunden?')
        other = self.send({'tempo': 'Angabe tempo 2 m/s', 'halt': 'Angabe halt nie'}[r['field']])
        self.assertEqual(other['kind'], 'missing')
        self.assertNotEqual(other['field'], r['field'])

    def test_measurement_and_output(self):
        r = self.send('Messnotiz X Plus | 1 0 0')
        self.assertEqual(r['field'], 'fehler')
        self.assertEqual(json.loads(self.send('Antworte als JSON. Angabe fehler 10 %')['reply']), {'answer': .9})
        self.assertEqual(json.loads(self.send('Korrektur ausgang Minus')['reply']), {'answer': .1})
        self.assertEqual(self.send('Korrektur achse Y')['value'], .5)
        self.assertEqual(self.send('Messnotiz | 0 0 0')['value'], .5)
        self.assertEqual(self.send('Messnotiz Plus 10 % | 1 0 0')['field'], 'achse')

    def test_foreign_invalid_and_unknown(self):
        for text in ('Messnotiz X Y Plus | 0 0 1', 'Messnotiz X kein Plus 12 % | 1 0 0',
                     'Messnotiz X Plus 10 s | 0 0 1', 'Messnotiz X Minus 41 % | 1 0 0',
                     'Messnotiz X Plus 10 % | 1 1 1', 'Fahrt zeit 12 s, zeit 5 s',
                     'Fahrt tempo 3 km/h', 'Fahrt tempo 3 m/s, porto 3 €', 'Versand porto -4 €',
                     'Versand der Akte Fahrt tempo 5 m/s', 'Messnotiz X Plus 2 % | nan 0 0'):
            self.assertEqual(self.send(text)['kind'], 'unknown', text)
        with self.assertRaises(ValueError):
            self.send('Angabe fehler 0 %')
        with self.assertRaises(ValueError):
            Frame('versand', {'porto': True})

    def test_weight_swap_and_budget(self):
        f = parse_task('Fahrt zeit 3 s')
        options = candidates(f.completions(self.reader))
        self.assertNotEqual(select(options, self.weights), select(options, [-v for v in self.weights]))
        self.assertFalse(resolvable(f, {'halt': 'nie', 'tempo': 2, 'zeit': 3}))
        self.assertEqual(decide(f, self.reader, self.weights, allow_question=False)['kind'], 'unknown')
        rebuilt = policy()
        stored = json.loads((OUT / 'policy.json').read_bytes())
        for a, b in zip(rebuilt.pop('weights'), stored.pop('weights'), strict=True):
            self.assertAlmostEqual(a, b, delta=5e-11)
        self.assertEqual(rebuilt, stored)
        bad = self.folder / 'bad.json'
        bad.write_bytes((OUT / 'policy.json').read_bytes() + b' ')
        with self.assertRaises(ValueError):
            read_policy(bad, self.anchor)
        with self.assertRaises(ValueError):
            read_policy(OUT / 'policy.json', 'mismatched')

    def test_bad_question_never_reveals_answer(self):
        r = decide(parse_task('Versand Warenwert 20 €, Porto 3 €'), self.reader, self.weights)
        verify_request(r, 'plain')
        for change in (dict(to='nutzer'), dict(reply='Was fehlt?')):
            with self.assertRaises(RuntimeError):
                verify_request({**r, **change}, 'plain')

    def test_no_hidden_commands_or_partial_writes(self):
        self.send('Fahrt zeit 3 s, tempo 2 m/s, halt nie')
        self.send('Merken')
        for text in ('Frage: Widerruf', 'Antworte kurz. Widerruf', 'Merken Answer briefly.'):
            with self.assertRaises(ValueError):
                self.send(text)
        self.assertEqual(self.send('Öffnen')['value'], 6)
        self.send('Korrektur tempo 4 m/s')
        factory = tempfile.NamedTemporaryFile
        def fail(**kw):
            tmp = factory(**kw)
            def broken(b):
                tmp.file.write(b[:36])
                raise OSError('disk full')
            tmp.write = broken
            return tmp
        with patch('tempfile.NamedTemporaryFile', side_effect=fail), self.assertRaises(OSError):
            self.send('Merken')
        self.assertEqual(self.send('Öffnen')['value'], 6)
        self.send('Widerruf')
        self.assertEqual(self.send('Öffnen')['kind'], 'unknown')
        self.assertEqual(list(self.folder.iterdir()), [])

    def test_scope_and_invalid_note(self):
        self.send('Messnotiz X Plus 10 % | 1 0 0')
        self.send('Merken')
        p = self.folder / 'notiz11bc.json'
        obj = json.loads(p.read_bytes())
        self.assertNotIn('text', obj)
        p.write_text(json.dumps({**obj, 'anchor': 'other'}))
        with self.assertRaises(ValueError):
            self.send('Öffnen')
        with self.assertRaises(ValueError):
            self.send('Merken')
        with self.assertRaises(ValueError):
            self.app.handle(dict(op='learn', steps=1))
