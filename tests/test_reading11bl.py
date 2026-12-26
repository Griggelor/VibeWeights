"""Role and action checks for the experimental German reader."""
from itertools import permutations
from unittest import TestCase

from study11bc import OUT, parent
from vibeweights.access11bc import strip_style
from vibeweights.questions11bc import Frame, decide, read_policy
from vibeweights.reading11bl import prose


class Roles(TestCase):
    @classmethod
    def setUpClass(cls):
        _, extension, anchor = parent()
        cls.reader = extension['reader']
        cls.weights = read_policy(OUT / 'policy.json', anchor)

    def answer(self, text):
        cue, style = strip_style(text)
        return decide(prose(cue), self.reader, self.weights, style)

    def test_tariff_is_not_a_purchase(self):
        for price in (2, 8):
            for threshold in (11, 37, 90):
                clauses = [f'Unter {threshold} € Warenwert fallen {price} € Porto an.',
                           f'Ab {threshold} € ist der Versand frei.']
                for parts in permutations(clauses):
                    text = ' '.join(parts) + ' Was kostet mein Versand?'
                    self.assertEqual(prose(text), Frame('versand', dict(porto=price, freigrenze=threshold)))
                    answer = self.answer(text)
                    self.assertEqual((answer['kind'], answer['field'], answer['to']),
                                     ('missing', 'warenwert', 'nutzer'))
                    for offset, expected in ((-1, price), (0, 0), (1, 0)):
                        complete = f'Mein Einkauf kostet {threshold+offset} €. ' + text
                        self.assertEqual(self.answer(complete)['value'], expected)

    def test_decimals_and_order(self):
        for parts in permutations(['Versandkosten 3,60 Euro.', 'Warenwert 13,50 EUR.',
                                   'Kostenloser Versand ab 13,51 €.']):
            self.assertEqual(self.answer(' '.join(parts) + ' Wie viel Porto zahle ich?')['value'], 3.6)
        self.assertEqual(self.answer('Ab 45 € versandkostenfrei. Warenwert 40 €. Was kostet der Versand?')['field'],
                         'porto')

    def test_motion_roles_not_assigned_by_size_or_order(self):
        for end, stop in ((6, 9), (12, 4), (7, 7)):
            for parts in permutations([f'Ich beobachte den Bus {end} Sekunden lang.',
                                       f'Nach {stop} s hält er an.', 'Er fährt mit 3 m/s.']):
                text = ' '.join(parts) + ' Wie weit kommt der Bus?'
                self.assertEqual(prose(text), Frame('fahrt', dict(zeit=end, halt=stop, tempo=3)))
                self.assertEqual(self.answer(text)['value'], 3 * min(end, stop))

    def test_motion_spelling_and_style(self):
        for word in ('gleichmäßig', 'GLEICHMÄSSIG', 'gleichmaessig', 'konstant'):
            text = f'Wie weit rollt der Wagen {word} mit 1,5 m/s in 6 s?'
            self.assertEqual(self.answer('Antworte als JSON. ' + text)['reply'], '{"answer": 9.0}')
            self.assertEqual(self.answer(text.replace('mit 1,5 m/s ', ''))['field'], 'tempo')
        self.assertEqual(prose('Ein Bus fährt mit 8 m/s und hält nach 4 s an. Wie weit kommt er?').facts,
                         dict(tempo=8, halt=4))

    def test_measurement_interventions(self):
        for axis, projection in zip('XYZ', (.2, -.4, .6), strict=True):
            for sign, factor in [('Plus', 1), ('Minus', -1)]:
                for rate in (0, 12.5, 40):
                    text = f'Messung {axis} mit Ausgang {sign} und {rate} % Fehler | 0.2 -0.4 0.6'
                    expected = .5 + factor * projection * (.5 - rate / 100)
                    self.assertAlmostEqual(self.answer(text)['value'], expected)
        self.assertEqual(self.answer('Messung X mit Ausgang Minus | 1 0 0')['field'], 'fehler')

    def test_explicit_scope(self):
        for clause in ('kein Porto', 'ohne Versandkosten', 'versandkostenfrei'):
            text = f'Ab 21 € {clause}, sonst 6 € Porto. Wie viel kostet der Versand bei 20 € Warenwert?'
            self.assertEqual(self.answer(text)['value'], 6)
        for clause in ('ohne Halt', 'ohne Stopp'):
            self.assertEqual(self.answer(f'Wie weit fährt der Bus in 9 s mit 3 m/s {clause}?')['value'], 27)
        self.assertEqual(self.answer('Wie weit fährt der Bus in 9 s mit 3 m/s, wenn er 4 s nach dem Start stoppt?')['value'], 12)

    def test_public_development_sets(self):
        from reading11bl import run
        result = run()
        self.assertTrue(result['passed'])
        self.assertEqual(result['results']['speech11bc_c.json']['bc']['wrong_direct'], 1)
        self.assertEqual(sum(r['bc']['correct'] for r in result['results'].values()), 20)

    def test_refuse_unsupported_semantics(self):
        for text in (
            'Ab 50 € gratis. Sonst 5 €. Mein Warenwert ist unbekannt. 44 € Warenwert. Was kostet mein Versand?',
            'Warenwert 18 €. Ab 40 € kostenlos, sonst 7 € Porto. Der Versand ist frei. Was kostet der Versand?',
            'Wie weit fährt der Bus in 9 s mit 3 m/s, wenn er 4 s vor dem Ende stoppt?',
            'Messung X, Minus, Fehlerquote 15 %. Wie wahrscheinlich ist ein Fehler? | 0.1 0.4 0.2',
            'Unter 44 € Warenwert fallen 5 € Porto an, ab 45 € ist der Versand frei. Was kostet mein Versand?',
            'Unter 40 € ist der Versand kostenlos. Warenwert 50 €. Porto 5 €. Was kostet der Versand?',
            'Mein Warenwert ist 44 €. Ab 40 € ist der Versand frei. Porto 5 €. Was kostet der Versand mit Rabatt?',
            'Ab 30 € ist das Porto frei. Sonst 5 €. Was kostet der Versand? 12 €.',
            'Warenwert 33 €. Versand 4 €. Ab 30 € ist der Versand nicht kostenlos. Was kostet der Versand?',
            'Was kostet mein Warenkorb mit Versand? Porto 5 €. Warenwert 20 €. Ab 35 € portofrei.',
            'Porto 4 €. Warenwert 17 €. Ab 30 € gratis. Wie hoch ist der Warenwert ohne Versand?',
            'Was kostet der Versand? Warenwert 7 €. Warenwert 8 €. Porto 3 €. Ab 20 € gratis.',
            'Wie weit fährt der Bus konstant mit 3 m/s für - 5 Sekunden?',
            'Wie weit fährt der Bus konstant mit 3 m/s für 5 Sekunden ohne Halt und stoppt nach 1 s?',
            'Wie weit fährt der Wagen konstant 2 m/s und 3 m/s für 4 Sekunden?',
            'Wie weit fährt der Zug mit 4 km/h in 6 s?',
            'Wie weit fährt der Wagen mit 3 m/s² für 5 s?',
            'Wie weit fährt der Bus konstant mit 2 m/s für 4 oder 8 Sekunden?',
            'Ein Auto beschleunigt gleichmäßig für 9 Sekunden auf 12 m/s. Wie weit kommt es?',
            'Wie weit fährt der Bus konstant mit 4 m/s in 8 s? Wie schnell fährt er?',
            'Wie wahrscheinlich ist Plus bei Messung X mit 10 Prozent asymmetrischem Anzeigefehler? | 1 0 0',
            'Messung Y oder X Plus | 0 1 0', 'Messung Y Plus und Minus | 0 1 0',
            'Messung Plus X mit 41 % Fehler | 1 0 0', 'Messung X Plus | 1 1 0',
            'Wie kalibriere ich die Messung X Plus mit 5 % Fehler? | 1 0 0',
            'Messung X Plus mit 1 % Fehler | 0 1 0 | 1 0 0', 'Messung X Plus | 0 1 0e-1',
            'Wie weit fährt der Bus mit 3 m/s in 2.5.5 s?', 'a' * 501, '', None,
        ):
            with self.subTest(text=text), self.assertRaises(ValueError):
                prose(text)
