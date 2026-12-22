import json
import sys
from pathlib import Path

import unittest


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    from vibeweights.relations11v import search, predict, unique_nodes
    from tasks11r import partition
    import trial_relations11v as trial


@unittest.skipIf(np is None, 'numpy unavailable')
class Experiment(unittest.TestCase):
    def test_generic_linear_task_and_restart(self):
        xs = [(i, j) for i in range(-4, 5) for j in range(-2, 3)]
        task = [(x, 3*x[0] - 2*x[1] + 4) for x in xs]
        result = search([task], [task], depth=1, terms=4)
        assert np.allclose(predict(result['models'][0], xs), [v for _, v in task])
        assert result == search(json.loads(json.dumps([task])), json.loads(json.dumps([task])), depth=1, terms=4)
        assert unique_nodes(result['models']) > 0


    def test_segregated_panels_and_replay(self):
        result, args = trial.experiment(7)
        train, probe, _ = args
        assert {partition(r[0]) for r in train[0]} == {'train'}
        assert {partition(r[0]) for r in probe[0]} == {'probe'}
        assert not set(map(lambda r: tuple(r[0]), train[0])) & set(map(lambda r: tuple(r[0]), probe[0]))
        proof = trial.verify(*args)
        assert proof['restart'] and proof['deletion'] and proof['changed']
        assert result['observations']['final_numeric_value']
        for arm in result['arms'].values():
            for task in arm['tasks'].values():
                for panel in task.values():
                    assert panel['n'] in (128, 192)
                    assert 0 <= panel['exact'] <= panel['n']
                    assert 0 <= panel['outcome'] <= panel['n']
                    assert partition(panel['example']['input']) in {'shift', 'boundary'}


    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            search([], [])
        with self.assertRaises(ValueError):
            search([[((1,), float('nan'))]], [[((1,), 1)]])
