import json
import unittest
from vibeweights.diagnosis11w import learn, naive


class DiagnosisTest(unittest.TestCase):
    def test_blind_first_disagreement_and_correct_candidate(self):
        def stage(obs, ref, choices):
            return {'observed': obs, 'reference': ref, 'candidates': choices}
        good = stage([1, 2], [1, 2], [[1, 2], [2, 1]])
        bad = stage([0, 0], [1, 2], [[0, 0], [1, 2]])
        data = {'healthy_accused': [good, good, good], 'anonymous': [good, bad, bad]}
        expected = {'anonymous': {'stage': 1, 'candidate': 1, 'errors': 0},
                    'healthy_accused': None}
        self.assertEqual(learn(data), expected)
        self.assertEqual(learn(json.loads(json.dumps(data))), expected)
        self.assertEqual(learn({'anonymous': data['anonymous']}), {'anonymous': expected['anonymous']})
        self.assertEqual(naive({'anonymous': bad})['anonymous']['stage'], 2)

    def test_ambiguity_tie_uses_stable_order(self):
        bad = {'observed': [0], 'reference': [1], 'candidates': [[1], [1]]}
        self.assertEqual(learn({'x': [bad]})['x']['candidate'], 0)


if __name__ == '__main__':
    unittest.main()
