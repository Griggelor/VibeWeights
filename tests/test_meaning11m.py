import json
import unittest

from vibeweights.meaning11m import Lexicon, evidence, parse_question, question


class MeaningTest(unittest.TestCase):
    def test_learning_transfer_and_new_composition(self):
        lex = Lexicon()
        self.assertTrue(lex.observe(evidence('Garten', 'verblüht', 20, 1, 2, -3, 0)))
        lex.observe(evidence('Lager', 'umlagert', 30, 2, 4, -1, 1))
        self.assertEqual(lex.signature('verblüht'), (-3, 0))
        self.assertEqual(lex.signature('umlagert'), (-1, 1))
        self.assertEqual(lex.predict(question('Biologie', 50, 5, [('umlagert', 7), ('verblüht', 3)])), (34, 12))

    def test_same_event_multiple_scales_and_conflict(self):
        lex = Lexicon()
        lex.observe(evidence('a', 'sprozzelt', 3, 9, 2, 2, -1))
        lex.observe(evidence('b', 'sprozzelt', 8, 8, 3, 2, -1))
        lex.observe(evidence('c', 'summt', 1, 1, 1, 0, 5))
        self.assertEqual(lex.signature('sprozzelt'), (2, -1))
        lex.observe(evidence('c', 'sprozzelt', 3, 9, 1, -2, 1))
        self.assertIsNone(lex.signature('sprozzelt'))
        self.assertIsNone(lex.predict(question('x', 9, 9, [('summt', 1), ('sprozzelt', 1)])))
        self.assertEqual(lex.predict(question('x', 9, 9, [('summt', 2)])), (9, 19))
        self.assertIsNone(lex.predict(question('x', 9, 9, [('unbekannt', 1)])))

    def test_special_names_and_parser(self):
        domain, verb = 'Raum, "Nord"\n🪴', 'neu, "seltsam"\nü'
        q = question(domain, 3, -8, [(verb, 2), ('zweites', 1)])
        self.assertEqual(parse_question(q), (domain, 3, -8, [(verb, 2), ('zweites', 1)]))
        lex = Lexicon()
        lex.observe(evidence(domain, verb, 1, 2, 3, 4, -2))
        lex.observe(evidence('x', 'zweites', 0, 0, 1, 1, 1))
        self.assertEqual(lex.predict(q), (12, -11))

    def test_invalid_is_ignored(self):
        lex = Lexicon()
        for text in ('gar kein Beleg', evidence('x', 'v', 1, 2, 2, 3, 4).replace('A 7', 'A 8'),
                     evidence('x', 'v', 1, 2, 1, 3, 4) + ' extra'):
            self.assertFalse(lex.observe(text))
        self.assertEqual(lex.state(), {'version': 1, 'events': []})
        self.assertIsNone(parse_question(question('x', 1, 2, [('v', 1)]) + ' '))
        self.assertIsNone(parse_question(question('x', 1, 2, [('v', 1)]).replace('1-mal?', '0-mal?')))
        with self.assertRaises(ValueError):
            question('x', 0, 0, [])

    def test_canonical_state_and_provenance(self):
        samples = [evidence('B', 'z', 10, 4, 2, -1, 1),
                   evidence('A', 'z', 5, 5, 1, -1, 1),
                   evidence('X', 'a', 1, 2, 1, 1, 0)]
        one, two = Lexicon(), Lexicon()
        for text in samples + samples[:1]:
            one.observe(text)
        for text in reversed(samples):
            two.observe(text)
        self.assertEqual(one.state(), two.state())
        state = json.loads(json.dumps(one.state()))
        self.assertEqual(state['events'][1]['signature'], [-1, 1])
        self.assertEqual([x['domain'] for x in state['events'][1]['observations']], ['A', 'B'])


if __name__ == '__main__':
    unittest.main()
