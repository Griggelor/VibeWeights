import json
import unittest
try:
    import numpy as np
except ImportError:
    np = None
if np is not None:
    from vibeweights import questions11al as q
    from vibeweights.questions11aj import withdraw


def row(scene, partner, truth, answers, context=0):
    return {'scene': scene, 'partner': partner, 'sources': [f'scene:{scene}', f'scene:{partner}'],
            'truth': truth, 'answers': answers, 'context': context, 'margin': .1, 'coarse': 0}


@unittest.skipIf(np is None, "optional numpy")
class QuestionTests(unittest.TestCase):
    def test_teacher_routes_only_same_instruction_other_actor(self):
        frame = np.zeros((20, 48, 64))
        scenes = [(0, 3, frame, frame), (1, 4, frame, frame), (0, 4, frame, frame), (0, 3, frame, frame)]
        assert q.links(scenes) == {0: 2, 2: 0, 3: 2}


    def test_probability_harm_cost_and_matched_coverage(self):
        records = [row(0, 1, 0, [1, 0, 0]), row(1, 0, 0, [0, 1, 0])] * 4
        p = q.fit(records, q.ARMS)
        sensor = p['fallback']['sensor']
        assert sensor['error_probability'] == .5
        assert sensor['correction_given_error'] == 1
        assert sensor['harm_given_correct'] == 1
        assert abs(sensor['utility'] + .08) < 1e-10
        assert q.choose(p, 0) == 'confirm'
        for result in q.evaluate(records, p, q.ARMS).values():
            assert result['learned']['n'] == result['sensor']['n']
            assert result['learned']['teacher_requests'] == result['learned']['n']
            assert result['sensor']['camera_reads'] == result['sensor']['n']


    def test_withdraw_source_and_dependent_evidence_reload(self):
        rows = [row(0, 1, 0, [1, 0, 0]), row(2, 0, 0, [0, 0, 1]), row(3, 4, 0, [1, 0, 0])]
        remaining = withdraw(rows, ['scene:0'])
        assert remaining == rows[2:]
        assert q.fit(remaining, q.ARMS) == q.fit(json.loads(json.dumps(remaining)), q.ARMS)


    def test_no_instruction_disallows_teacher(self):
        records = [row(0, 1, 0, [1, 0, 0])]
        policy = q.fit(records, q.ARMS[:2])
        assert q.choose(policy, 0) == 'sensor'
        result = q.evaluate(records, policy, q.ARMS[:2])['100']
        assert result['learned']['teacher_requests'] == 0
