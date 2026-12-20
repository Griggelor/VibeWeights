import unittest

from vibeweights.lesson_de import Lesson
from vibeweights.link_de import parse


class LinkDeTests(unittest.TestCase):
    def test_base_facts(self):
        cases = {
            'In Nord trägt Paket Mira das Zeichen Stern.': Lesson('teach', 'Nord', 'sign', 'Mira', 'Stern'),
            'In Nord hat Paket Mira die Farbe Rot.': Lesson('teach', 'Nord', 'color', 'Mira', 'Rot'),
            'In Nord führt Stern im Standardversand nach Berlin.': Lesson('teach', 'Nord', 'standard', 'Stern', 'Berlin'),
            'In Nord führt Stern im Expressversand nach Köln.': Lesson('teach', 'Nord', 'express', 'Stern', 'Köln'),
            'In Nord hat Tier Fina das Futter Heu.': Lesson('teach', 'Nord', 'food', 'Fina', 'Heu'),
            'In Nord hat Tier Fina das Spielzeug Ball.': Lesson('teach', 'Nord', 'toy', 'Fina', 'Ball'),
            'In Nord führt Heu am Morgen zu Anna.': Lesson('teach', 'Nord', 'morning', 'Heu', 'Anna'),
            'In Nord führt Heu am Abend zu Erik.': Lesson('teach', 'Nord', 'evening', 'Heu', 'Erik'),
        }
        for sentence, expected in cases.items():
            with self.subTest(sentence=sentence):
                self.assertEqual(parse(sentence), expected)

    def test_examples_are_distinct_from_facts(self):
        self.assertEqual(parse('Beispiel: In Nord geht Paket Mira nach Berlin.'),
                         Lesson('example', 'Nord', 'journey', 'Mira', 'Berlin'))
        self.assertEqual(parse('Beispiel: In Nord betreut Anna das Tier Fina.'),
                         Lesson('example', 'Nord', 'care', 'Fina', 'Anna'))
        self.assertEqual(parse('Korrektur: Beispiel: In Nord geht Paket Mira nach Berlin.'),
                         Lesson('example', 'Nord', 'journey', 'Mira', 'Berlin'))
        self.assertEqual(parse('Korrektur: In Nord hat Paket Mira die Farbe Rot.'),
                         Lesson('teach', 'Nord', 'color', 'Mira', 'Rot'))

    def test_questions_for_every_kind(self):
        cases = {
            'Welches Zeichen trägt Paket Mira in Nord?': 'sign',
            'Welche Farbe hat Paket Mira in Nord?': 'color',
            'Wohin führt Stern im Standardversand in Nord?': 'standard',
            'Wohin führt Stern im Expressversand in Nord?': 'express',
            'Was frisst Tier Fina in Nord?': 'food',
            'Womit spielt Tier Fina in Nord?': 'toy',
            'Wohin führt Heu am Morgen in Nord?': 'morning',
            'Wohin führt Heu am Abend in Nord?': 'evening',
            'Wohin geht Paket Mira in Nord?': 'journey',
            'Wer betreut Tier Fina in Nord?': 'care',
        }
        for sentence, kind in cases.items():
            with self.subTest(sentence=sentence):
                self.assertEqual(parse(sentence), Lesson('ask', 'Nord', kind,
                                                         'Fina' if kind in {'food', 'toy', 'care'} else
                                                         'Heu' if kind in {'morning', 'evening'} else
                                                         'Stern' if kind in {'standard', 'express'} else 'Mira'))

    def test_withdrawals_for_every_kind(self):
        cases = {
            'Vergiss das Zeichen von Paket Mira in Nord.': ('sign', 'Mira'),
            'Vergiss die Farbe von Paket Mira in Nord.': ('color', 'Mira'),
            'Vergiss den Standardversand für Stern in Nord.': ('standard', 'Stern'),
            'Vergiss den Expressversand für Stern in Nord.': ('express', 'Stern'),
            'Vergiss das Futter von Tier Fina in Nord.': ('food', 'Fina'),
            'Vergiss das Spielzeug von Tier Fina in Nord.': ('toy', 'Fina'),
            'Vergiss das Ziel von Heu am Morgen in Nord.': ('morning', 'Heu'),
            'Vergiss das Ziel von Heu am Abend in Nord.': ('evening', 'Heu'),
            'Vergiss das Beispiel für Paket Mira in Nord.': ('journey', 'Mira'),
            'Vergiss das Beispiel für Tier Fina in Nord.': ('care', 'Fina'),
        }
        for sentence, (kind, key) in cases.items():
            with self.subTest(sentence=sentence):
                self.assertEqual(parse(sentence), Lesson('withdraw', 'Nord', kind, key))

    def test_normalization_and_strict_rejection(self):
        self.assertEqual(parse('In SU\u0308D trägt Paket MIRA das Zeichen STERN.'),
                         Lesson('teach', 'Süd', 'sign', 'Mira', 'Stern'))
        invalid = [
            '', 'In Nord hat Paket Mira die Farbe Rot und Blau.',
            'In Nord trägt Paket Mira nicht das Zeichen Stern.',
            'Korrektur: Wer betreut Tier Fina in Nord?',
            'In Nord führt Stern im Versand nach Berlin.',
            'Beispiel: In Nord hat Paket Mira die Farbe Rot.',
            'In Nord hat Tier Fina das Futter Heu?',
            'Vergiss die Farbe von Paket Mira in Nord?',
            'In Nord trägt Paket Sie das Zeichen Stern.',
            'In Nord trägt Paket Mira das Zeichen Standardversand.',
            'Wohin geht Paket Mira?', None, 42,
        ]
        for sentence in invalid:
            with self.subTest(sentence=sentence):
                with self.assertRaises(ValueError):
                    parse(sentence)


if __name__ == '__main__':
    unittest.main()
