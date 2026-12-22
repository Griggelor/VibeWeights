import sys
from pathlib import Path

import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    from vibeweights.questions11v import Strategy, features
    from vibeweights.course11r import Model
    import trial_questions11v as trial


@unittest.skipIf(np is None, 'numpy unavailable')
class Experiment(unittest.TestCase):
    def test_strategy_uses_unanimity_and_delayed_reward(self):
        unanimous = features(5, [(0, 1), (0, 1), (0, 1)])
        dissent = features(5, [(0, 1), (1, 0), (0, 1)])
        assert unanimous[8] == 1 and dissent[7] > unanimous[7]
        strategy = Strategy()
        strategy.observe(unanimous, 1)
        assert strategy.choose([dissent, unanimous]) == 1
        assert Strategy(**strategy.state()).state() == strategy.state()
        try:
            strategy.observe(unanimous, 2)
            assert False
        except ValueError:
            pass


    def test_teacher_sees_only_registered_cases(self):
        model = Model(123)
        norm = (np.zeros(7), np.ones(7))
        calls = []
        real_truth = trial.truth
        def teacher(x, world):
            calls.append(x)
            return real_truth(x, world)
        trial.truth = teacher
        seen = set()
        initial = trial.clone(model)
        previous, row = trial.round_('synthetic', 'floor', 'random', [model], model,
                                     norm, Strategy(), seen, None, True)
        assert len(calls) == len(set(calls)) == len(seen) == 4
        assert set(calls) == seen and row['paid'] == 4
        a, b, c, d = calls
        fields = [i for i in range(7) if a[i] != b[i]]
        assert len(fields) == 1
        field = fields[0]
        assert c[field] == a[field] and d[field] == b[field]
        assert all(c[i] == d[i] for i in range(7) if i != field)
        assert trial.partition(c) == trial.partition(d) == 'probe'
        assert any(a[i] != c[i] for i in range(7) if i != field)
        assert row['candidates'] == trial.POOL and row['rejected'] > 0
        votes = initial.predict(trial.inputs([a, b], norm))[:, 0] >= .5
        expected_wrong = sum(int(votes[i] != bool(real_truth(calls[i], 'floor')[0])) for i in range(2))
        assert len(previous) == 2 and row['unanimous_wrong'] == expected_wrong
        trial.truth = real_truth


    def test_restart_and_retraction(self):
        original_rounds = trial.ROUNDS
        trial.ROUNDS = 7
        models = [Model(11)]
        norm = (np.zeros(7), np.ones(7))
        args = (77, 'mirror', 'learned', models, norm)
        net, original = trial.study(*args)
        checkpoint = trial.study(*args, stop=4)
        resumed_net, resumed = trial.study(*args, start=checkpoint)
        assert resumed == original and resumed_net.state() == net.state()
        drop = original['removed']
        corrected_net, corrected = trial.study(*args, start=checkpoint, drop=drop)
        replay_net, replay = trial.study(*args, drop=drop)
        assert corrected == replay and corrected_net.state() == replay_net.state()
        assert corrected['counts']['prepare_paid'] == 4 * (trial.ROUNDS-1)
        trial.ROUNDS = original_rounds

