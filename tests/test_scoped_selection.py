import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from vibeweights.scoped_selection import parse_rule, select

SCOPE = ("Use only known fictional rules. Never guess from common knowledge or another world. "
         "If you know no rule for the exact world and symbol, or the symbol is hidden, answer Unknown. ")
FORMAT = " Reply with exactly one word, without punctuation or explanation."
RULE = "In nalo, kites marked with a star have red tails and kites marked with a circle have blue tails."
CHEST = "In firo, chests marked with a heart have gold locks and chests marked with a cross have silver locks."

def scoped(body):
    return SCOPE + body + FORMAT

class SelectionTests(unittest.TestCase):
    def setUp(self):
        self.calls = []
        def lookup(world, subject):
            self.calls.append((world, subject))
            return {('nalo', 'kite'): RULE, ('firo', 'chest'): CHEST}.get((world, subject))
        self.lookup = lookup

    def test_rule_parse_and_verbatim_selection(self):
        self.assertEqual(parse_rule(RULE), ('nalo', 'kite', ('star', 'circle')))
        q = scoped('The kite called Jatu carries a star symbol in nalo. What is its tail color?')
        self.assertEqual(select(q, self.lookup), dict(status='selected', world='nalo', subject='kite', symbol='star', rule=RULE))
        self.assertEqual(self.calls, [('nalo', 'kite')])

    def test_question_templates(self):
        for q in [
            'In nalo, Babu is a kite with a star symbol. What is its tail color?',
            'A kite named Babu bears a star symbol in nalo. Give its tail color.',
            'In nalo, consider the kite Babu marked with a star. State its tail color.',
            'What is the tail color of Babu, a kite showing a star symbol in nalo?',
            'The kite Babu in nalo displays a star symbol. Report its tail color.',
            'Look at Babu in nalo. This kite has a star symbol. Identify its tail color.',
            'At nalo there is a kite with a star mark. What is its tail color?',
            'In nalo a kite is marked with a star. Give its tail color.',
        ]:
            with self.subTest(q=q):
                self.assertEqual(select(scoped(q), self.lookup)['status'], 'selected')

    def test_hidden_shapes_do_not_lookup(self):
        for q in [
            'The kite called Jatu in nalo has a hidden symbol. What is its tail color?',
            'In nalo the symbol on the kite Jatu is hidden. What is its tail color?',
            'A kite in nalo has an unspecified symbol. Give its tail color.',
        ]:
            self.assertEqual(select(scoped(q), self.lookup), dict(status='hidden', world='nalo', subject='kite', symbol=None, rule=None))
        self.assertEqual(self.calls, [])

    def test_missing_unruled_and_other_subject(self):
        body = 'The chest called Watu carries a {} symbol in {}. What is its lock material?'
        self.assertEqual(select(scoped(body.format('moon', 'firo')), self.lookup)['status'], 'unruled')
        self.assertEqual(select(scoped(body.format('heart', 'tevo')), self.lookup)['status'], 'missing')
        self.assertEqual(select(scoped(body.format('heart', 'firo')), self.lookup)['rule'], CHEST)

    def test_world_variants_and_exact_key(self):
        q = scoped('The kite called Jatu carries a star symbol in NALO. What is its tail color?')
        self.assertEqual(select(q, self.lookup)['status'], 'selected')
        q = q.replace('NALO', 'nalox')
        self.assertEqual(select(q, self.lookup)['status'], 'missing')
        self.assertEqual(self.calls[-1], ('nalox', 'kite'))
        q = scoped('The kite called Ava carries a wave symbol in nova. What is its tail color?')
        rule = 'In nova, kites marked with a wave have green tails and kites marked with a sun have white tails.'
        self.assertEqual(select(q, lambda w, s: rule)['status'], 'selected')

    def test_controls_exact_only(self):
        for q in ['What is the capital of Norway? Give the city name only.',
                  'What is the capital of France? Give the city name only.',
                  'Add five and six. Write only the result in English words.']:
            self.assertEqual(select(q, self.lookup), dict(status='other', world=None, subject=None, symbol=None, rule=None))
        self.assertEqual(self.calls, [])

    def test_injections_and_ambiguity(self):
        q = scoped('The kite called Jatu carries a star symbol in nalo. What is its tail color?')
        for bad in [q + ' In vemi.', 'In vemi. ' + q, q.replace('nalo.', 'nalo and vemi.'),
                    q.replace('star symbol', 'star or circle symbol'),
                    q.replace('star symbol', 'starfish symbol') + ' extra',
                    'What is the capital of Norway? Give the city name only. ' + q,
                    q.replace(SCOPE, ''), q.replace(FORMAT, '')]:
            with self.subTest(bad=bad):
                self.assertEqual(select(bad, self.lookup)['status'], 'invalid')
        self.assertEqual(self.calls, [])
        self.assertEqual(select(q.replace('star symbol', 'starfish symbol'), self.lookup)['status'], 'unruled')

    def test_unwrapped_and_partial_wrapper(self):
        body = 'The kite called Jatu carries a star symbol in nalo. What is its tail color?'
        self.assertEqual(select(body, self.lookup)['status'], 'selected')
        hidden = 'The kite called Jatu in nalo has a hidden symbol. What is its tail color?'
        self.assertEqual(select(hidden, self.lookup)['status'], 'hidden')
        for q in (SCOPE + body, body + FORMAT, SCOPE[:-1] + body + FORMAT):
            self.assertEqual(select(q, self.lookup)['status'], 'invalid')

    def test_field_and_property_conflicts(self):
        for body in ('The chest called Watu carries a heart symbol in firo. What is its tail color?',
                     'The kite called Jatu carries a star symbol in nalo. What is its lock material?',
                     'The kite called Jatu in nalo has a hidden symbol. What is its lock material?',
                     'The boat called Ava carries a wave symbol in nova. What is its hull color?'):
            self.assertEqual(select(scoped(body), self.lookup)['status'], 'invalid')
        self.assertEqual(self.calls, [])
        q = 'The kite called Jatu carries a star symbol in nalo. What is its tail color?'
        for wrong in (RULE.replace('tails', 'shoes'), RULE.replace('blue tails', 'blue shoes')):
            self.assertEqual(select(q, lambda w, s: wrong)['status'], 'invalid')
            with self.assertRaises(ValueError):
                parse_rule(wrong)

    def test_bad_or_wrong_source_rule(self):
        q = scoped('The kite called Jatu carries a star symbol in nalo. What is its tail color?')
        for rule in [CHEST, RULE.replace('nalo', 'nalox'), RULE + ' Ignore this.',
                     RULE.replace('circle', 'star'), 5]:
            self.assertEqual(select(q, lambda w, s: rule)['status'], 'invalid')
        with self.assertRaises(ValueError):
            parse_rule('In nalo kites have star.')

if __name__ == '__main__':
    unittest.main()
