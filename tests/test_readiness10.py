import json
import pathlib
import sys
import unittest

from vibeweights import readiness10 as r
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'scripts'))
try:
    import trial_readiness10 as harness
finally:
    sys.path.pop(0)

class ReadinessTest(unittest.TestCase):
    def test_six_worlds_and_elimination(self):
        self.assertEqual(len(r.HYPOTHESES), 6)
        for mapping in r.HYPOTHESES:
            evidence = r.Evidence('w')
            self.assertEqual(len(r.matching([])), 6)
            evidence = evidence.teach('w', 'one', harness.make_demo(mapping, r.TOKENS[0]))
            self.assertEqual(len(r.matching([r.parse_demo(t) for _, t in evidence.records])), 2)
            evidence = evidence.teach('w', 'two', harness.make_demo(mapping, r.TOKENS[1]))
            self.assertEqual(r.matching([r.parse_demo(t) for _, t in evidence.records]), [mapping])
            self.assertEqual(r.Evidence.loads(evidence.dumps(), 'w', evidence.records), evidence)
            self.assertEqual(len(r.matching([r.parse_demo(t) for _, t in evidence.withdraw('two').records])), 2)

    def test_independent_simulation_and_renaming(self):
        # Hand-authored input and separate arithmetic: no generator or learner update.
        text = 'Am Anfang: Frieda 9, Dora 8, Emil 7. Dora daxelt Emil. Emil mippt Frieda. Dora wuselt Frieda. Wie viele Kugeln hat Dora? Hat Frieda mehr Kugeln als Emil?'
        for mapping in r.HYPOTHESES:
            state = {'Dora': 8, 'Emil': 7, 'Frieda': 9}
            for actor, verb, target in [('Dora', 'daxelt', 'Emil'), ('Emil', 'mippt', 'Frieda'), ('Dora', 'wuselt', 'Frieda')]:
                if mapping[verb] == 'plus':
                    state[actor] += 1
                if mapping[verb] in ('minus', 'transfer'):
                    state[actor] -= 1
                if mapping[verb] == 'transfer':
                    state[target] += 1
            evidence = r.Evidence('w')
            for i, token in enumerate(r.TOKENS[:2]):
                evidence = evidence.teach('w', str(i), harness.make_demo(mapping, token))
            self.assertEqual(r.answer(evidence, 'w', text), (state['Dora'], state['Frieda'] > state['Emil']))
            self.assertEqual(harness.reference_answer(text, mapping), (state['Dora'], state['Frieda'] > state['Emil']))

    def test_withdraw_consensus_and_abstention(self):
        mapping = dict(zip(r.TOKENS, r.ROLES))
        e = r.Evidence('w').teach('w', 'one', harness.make_demo(mapping, 'daxelt')).teach('w', 'two', harness.make_demo(mapping, 'mippt'))
        s = 'Am Anfang: Dora 4, Emil 4, Frieda 4. Dora mippt Emil. Wie viele Kugeln hat Emil? Hat Dora mehr Kugeln als Frieda?'
        self.assertEqual(r.answer(e.withdraw('two'), 'w', s), (None, False))
        self.assertEqual(r.answer(e, 'w', s), (4, False))
        self.assertEqual(r.answer(e.withdraw('two').teach('w', 'two', harness.make_demo(mapping, 'mippt')), 'w', s), (4, False))

    def test_rejects_bad_inputs(self):
        mapping = dict(zip(r.TOKENS, r.ROLES))
        e = r.Evidence('w').teach('w', 'one', harness.make_demo(mapping, 'daxelt')).teach('w', 'two', harness.make_demo(mapping, 'mippt'))
        bad = [lambda: e.teach('other', 'x', harness.make_demo(mapping, 'wuselt')),
               lambda: e.teach('w', 'bad', 'junk'),
               lambda: e.teach('w', 'bad', harness.make_demo(dict(zip(r.TOKENS, reversed(r.ROLES))), 'daxelt')),
               lambda: r.Evidence.loads(e.dumps(), 'w', e.withdraw('two').records),
               lambda: r.answer(e, 'other', 'junk'),
               lambda: r.answer(e, 'w', 'Am Anfang: Dora 0, Emil 0, Frieda 0. Dora mippt Emil. Wie viele Kugeln hat Dora? Hat Dora mehr Kugeln als Emil?'),
               lambda: r.answer(e, 'w', 'Am Anfang: Dora 1, Dora 2, Emil 3. Dora daxelt Emil. Wie viele Kugeln hat Dora? Hat Dora mehr Kugeln als Emil?')]
        for check in bad:
            with self.assertRaises(r.Invalid): check()

    def test_strict_evidence_json_and_world(self):
        for world in ('', 'bad world', None, 123):
            with self.assertRaises(r.Invalid):
                r.Evidence(world)
        for records in ({}, None, '', [None], [['id']], [[1, 'text']]):
            payload = json.dumps({'version': 1, 'world': 'w', 'records': records})
            with self.assertRaises(r.Invalid):
                r.Evidence.loads(payload, 'w')
        for version in (True, 1.0, '1', None):
            payload = json.dumps({'version': version, 'world': 'w', 'records': []})
            with self.assertRaises(r.Invalid):
                r.Evidence.loads(payload, 'w')
        for payload in ('null', '[]', '{}', 'not json', '{"version":1,"version":1,"world":"w","records":[]}'):
            with self.assertRaises(r.Invalid):
                r.Evidence.loads(payload, 'w')

    def test_heldout_surface_is_paired_and_no_training_names(self):
        stories = list(harness.stories())
        self.assertEqual(len(stories), 32)
        self.assertEqual(len(set(stories)), 32)
        self.assertEqual(stories, list(harness.stories()))
        for story in stories:
            self.assertTrue(all(name not in story for name in ('Anna', 'Berta', 'Clara')))
            r.parse_story(story)

if __name__ == '__main__':
    unittest.main()
