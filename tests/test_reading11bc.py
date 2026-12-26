from unittest import TestCase
from study11bc import OUT, parent
from vibeweights.questions11bc import decide, read_policy, Frame
from vibeweights.reading11bc import prose


class Reading(TestCase):
    @classmethod
    def setUpClass(cls):
        _, extension, anchor = parent()
        cls.reader = extension['reader']
        cls.weights = read_policy(OUT/'policy.json', anchor)

    def test_interventions(self):
        def read(text):
            return decide(prose(text), self.reader, self.weights)
        text = 'Messung X mit Ausgang Minus und 10 % Fehler | 1 0 0'
        self.assertEqual(read(text)['value'], .1)
        self.assertEqual(read(text.replace('Minus', 'Plus'))['value'], .9)
        self.assertEqual(read(text.replace(' X ', ' '))['field'], 'achse')
        self.assertEqual(read('Wie weit fährt der Bus konstant mit 2,5 m/s für 4 Sekunden?')['value'], 10)
        self.assertEqual(read('Wie weit fährt der Bus konstant mit 2,5 m/s?')['field'], 'zeit')

    def test_out_of_scope(self):
        for text in ('Wie ändere ich den Versand für 3 €?', 'Messung Y oder X Plus | 0 1 0',
                     'Wie weit fährt ein Bus mit 2 m/s nach 4 Jahren?',
                     'Wie weit fährt der Wagen konstant 2 m/s und 3 m/s für 4 Sekunden?',
                     'Messung Z Minus 3 % | 1 1 1'):
            with self.assertRaises(ValueError, msg=text):
                prose(text)
        for key, n in [('tempo', float('nan')), ('zeit', -1.), ('porto', 3.)]:
            with self.assertRaises(ValueError):
                Frame('fahrt', {key:n})
