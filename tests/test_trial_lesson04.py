"""Tests of the evaluator itself, using a small independent test double."""
import importlib.util
import pathlib
import sys
import unittest
from unittest.mock import patch

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
spec = importlib.util.spec_from_file_location('trial_lesson04', ROOT / 'scripts' / 'trial_lesson04.py')
trial = importlib.util.module_from_spec(spec)
spec.loader.exec_module(trial)

from vibeweights.lesson_de import parse


class FakeClassroom:
    def __init__(self):
        self.rules = {}
        self.pending = None
        self.model = self

    def reply(self, text):
        if text in ('Ja', 'Nein'):
            if text == 'Ja' and self.pending:
                lesson = self.pending
                key = (lesson.world, lesson.kind, lesson.key)
                if lesson.action == 'teach':
                    self.rules[key] = lesson.value
                else:
                    self.rules.pop(key, None)
            self.pending = None
            return 'OK'
        lesson = parse(text)
        if lesson.action != 'ask':
            self.pending = lesson
            return 'Bestätigen?'
        if lesson.kind == 'journey':
            sign = self.rules.get((lesson.world, 'sign', lesson.key))
            return self.rules.get((lesson.world, 'route', sign), trial.UNKNOWN)
        return self.rules.get((lesson.world, lesson.kind, lesson.key), trial.UNKNOWN)

    def dumps(self):
        # Test-only bridge; actual subprocess receives bytes alone.
        global saved_rules
        saved_rules = self.rules.copy()
        return b'fake-model'


def fake_cold(model, questions):
    assert model == b'fake-model'
    classroom = FakeClassroom()
    classroom.rules = saved_rules.copy()
    return [classroom.reply(q) for q in questions]


class EvaluatorTests(unittest.TestCase):
    def test_real_classroom_and_cold_process(self):
        report = trial.run()
        self.assertTrue(report['bestanden'], report)
        self.assertEqual((report['online'], report['kalt'], report['kindprozesse']), (174, 72, 3))

    def test_correct_answers_and_cold_count(self):
        report = trial.Report()
        with patch.object(trial, 'cold', fake_cold):
            trial.trial(trial.SEEDS[0], FakeClassroom(), report)
        result = report.result()
        self.assertTrue(result['bestanden'], result)
        self.assertEqual(result['kindprozesse'], 1)
        self.assertEqual(result['kalt'], 24)
        self.assertGreater(result['online'], 48)

    def test_wrong_cold_answer_is_rejected(self):
        def wrong(model, questions):
            answers = fake_cold(model, questions)
            answers[0] = 'Falsch'
            return answers
        report = trial.Report()
        with patch.object(trial, 'cold', wrong):
            trial.trial(trial.SEEDS[0], FakeClassroom(), report)
        result = report.result()
        self.assertFalse(result['bestanden'])
        self.assertEqual(result['fehler'], 1)
        self.assertIn('Falsch', result['abweichungen'][0]['detail'])

    def test_wrong_line_count_is_rejected(self):
        class Result:
            returncode = 0
            stdout = ''
            stderr = ''
        with patch.object(trial.subprocess, 'run', return_value=Result()):
            with self.assertRaisesRegex(RuntimeError, 'statt 1 Zeilen'):
                trial.cold(b'bytes', ['Wohin geht Paket Mira in Nord?'])

    def test_main_returns_failure_status(self):
        with patch.object(trial, 'run', return_value={'bestanden': False}):
            with patch('builtins.print'):
                self.assertEqual(trial.main(), 1)


if __name__ == '__main__':
    unittest.main()
