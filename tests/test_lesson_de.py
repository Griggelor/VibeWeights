import dataclasses
import unittest

from vibeweights.lesson_de import Lesson, parse


class LessonDeTests(unittest.TestCase):
    def test_examples(self):
        cases = {
            'In Nord trägt Paket Mira das Zeichen Stern.': Lesson('teach', 'Nord', 'sign', 'Mira', 'Stern'),
            'In Nord gehen Pakete mit Stern nach Berlin.': Lesson('teach', 'Nord', 'route', 'Stern', 'Berlin'),
            'Welches Zeichen trägt Paket Mira in Nord?': Lesson('ask', 'Nord', 'sign', 'Mira'),
            'Wohin gehen Pakete mit Stern in Nord?': Lesson('ask', 'Nord', 'route', 'Stern'),
            'Wohin geht Paket Mira in Nord?': Lesson('ask', 'Nord', 'journey', 'Mira'),
            'Vergiss das Zeichen von Paket Mira in Nord.': Lesson('withdraw', 'Nord', 'sign', 'Mira'),
            'Vergiss das Ziel für Stern in Nord.': Lesson('withdraw', 'Nord', 'route', 'Stern'),
            'Paket Mira hat in Nord das Zeichen Stern.': Lesson('teach', 'Nord', 'sign', 'Mira', 'Stern'),
            'Pakete mit Stern gehen in Nord nach Berlin.': Lesson('teach', 'Nord', 'route', 'Stern', 'Berlin'),
            'In Nord: Wohin geht Paket Mira?': Lesson('ask', 'Nord', 'journey', 'Mira'),
        }
        for sentence, expected in cases.items():
            with self.subTest(sentence=sentence):
                self.assertEqual(parse(sentence), expected)

    def test_supported_variants(self):
        cases = [
            ('Korrektur: In West trägt Paket Otto das Zeichen Mond.', Lesson('teach', 'West', 'sign', 'Otto', 'Mond')),
            ('Paket Otto trägt in West das Zeichen Mond', Lesson('teach', 'West', 'sign', 'Otto', 'Mond')),
            ('Paket Otto trägt das Zeichen Mond in West.', Lesson('teach', 'West', 'sign', 'Otto', 'Mond')),
            ('In West hat Paket Otto das Zeichen Mond.', Lesson('teach', 'West', 'sign', 'Otto', 'Mond')),
            ('Pakete mit Mond gehen nach Bonn in West.', Lesson('teach', 'West', 'route', 'Mond', 'Bonn')),
            ('Welches Zeichen hat Paket Otto in West?', Lesson('ask', 'West', 'sign', 'Otto')),
            ('In West: Welches Zeichen trägt Paket Otto?', Lesson('ask', 'West', 'sign', 'Otto')),
            ('In West: Welches Zeichen hat Paket Otto?', Lesson('ask', 'West', 'sign', 'Otto')),
            ('In West: Wohin gehen Pakete mit Mond?', Lesson('ask', 'West', 'route', 'Mond')),
        ]
        for sentence, expected in cases:
            with self.subTest(sentence=sentence):
                self.assertEqual(parse(sentence), expected)

    def test_nfc_and_consistent_case_without_folding_sharp_s(self):
        self.assertEqual(parse('In SU\u0308D trägt Paket MÄX das Zeichen STRASSE.'),
                         Lesson('teach', 'Süd', 'sign', 'Mäx', 'Strasse'))
        self.assertEqual(parse('In Süd trägt Paket Mäx das Zeichen STRAẞE.').value, 'Straße')
        self.assertNotEqual(parse('In Süd trägt Paket Mäx das Zeichen Straße.').value,
                            parse('In Süd trägt Paket Mäx das Zeichen Strasse.').value)
        self.assertEqual(parse('  In süd trägt Paket MIRA das Zeichen stern.  ').world, 'Süd')

    def test_names_length_and_reserved_words(self):
        self.assertEqual(parse('Wohin geht Paket ' + 'a' * 32 + ' in Nord?').key, 'A' + 'a' * 31)
        for sentence in [
            'Wohin geht Paket ' + 'a' * 33 + ' in Nord?',
            'In ' + 'a' * 33 + ' trägt Paket Mira das Zeichen Stern.',
            'In Nord trägt Paket Mira das Zeichen ' + 'a' * 33 + '.',
            'Wohin geht Paket sie in Nord?',
            'Wohin geht Paket Mira in sie?',
            'In Nord trägt Paket Mira das Zeichen nicht.',
            'In Nord trägt Paket Mira das Zeichen Stern2.',
            'In Nord trägt Paket Mira-Maus das Zeichen Stern.',
        ]:
            with self.subTest(sentence=sentence):
                with self.assertRaises(ValueError):
                    parse(sentence)

    def test_reject_ambiguous_negated_multiple_and_context_dependent(self):
        invalid = [
            '', 'Paket Mira trägt Stern.', 'Wohin geht Paket Mira?',
            'In Nord trägt es das Zeichen Stern.', 'In Nord trägt Paket Mira nicht das Zeichen Stern.',
            'In Nord gehen Pakete mit Stern nicht nach Berlin.',
            'In Nord trägt Paket Mira kein Zeichen.',
            'In Nord trägt Paket Mira das Zeichen Stern und Mond.',
            'In Nord trägt Paket Mira das Zeichen Stern. Wohin geht Paket Mira in Nord?',
            'In Nord trägt Paket Mira das Zeichen Stern oder Mond.',
            'In Nord trägt Paket Mira das Zeichen Stern, vielleicht.',
            'In Nord trägt Paket Mira das Zeichen Stern?',
            'Wohin geht Paket Mira in Nord.',
            'Korrektur: Wohin geht Paket Mira in Nord?',
            'Korrektur: Vergiss das Ziel für Stern in Nord.',
            'In Nord: In Süd trägt Paket Mira das Zeichen Stern.',
            'In Nord trägt Paket Mira das Zeichen Stern! ',
            'In Nord trägt Paket Mira das Zeichen Stern.\n',
            'In Nord trägt Paket Mira das Zeichen Stern.\x00',
            'In Nord trägt Paket Mira das Zeichen Stern. ' + 'x' * 513,
            None, 42,
        ]
        for sentence in invalid:
            with self.subTest(sentence=sentence):
                with self.assertRaises(ValueError):
                    parse(sentence)

    def test_lesson_is_frozen(self):
        with self.assertRaises(dataclasses.FrozenInstanceError):
            Lesson('ask', 'Nord', 'sign', 'Mira').key = 'Otto'


if __name__ == '__main__':
    unittest.main()
