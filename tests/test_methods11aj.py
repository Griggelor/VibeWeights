import json
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
try:
    import numpy as np
except ImportError:
    np = None
else:
    import methods11aj as task
    from vibeweights.methods11aj import Composed, lesson


@unittest.skipIf(np is None, 'optional NumPy')
class MethodsTests(unittest.TestCase):
    def data(self):
        return {'flower': np.arange(53) % 5, 'film': np.arange(67) % 11}

    def test_heldout_and_baselines(self):
        data = self.data()
        result = task.run(data, data, 3)
        self.assertLess(len(json.dumps(result).encode()), 4096)
        for name in ('nand', 'nor', 'xnor'):
            self.assertEqual(result['faelle'][name]['vorschlag']['deutung'], 1)
            self.assertEqual(result['faelle'][name]['vorschlag']['gesamt'], 67)
            self.assertEqual(result['faelle'][name]['tabelle']['deutung'], 0)
        for name in ('unbekannt', 'widerspruch'):
            self.assertEqual(result['faelle'][name]['vorschlag']['enthaltung'], 67)
        self.assertEqual(result, task.run(data, data, 3))
        taught = {r[0] for r in lesson()}
        self.assertTrue(all(phrase not in taught for _, phrase, _ in task.CASES[:3]))

    def test_operator_selected_from_lessons(self):
        rows = [(p, a, b, (1-y if p.startswith('umgekehrt ') else y))
                for p, a, b, y in lesson()]
        model = Composed().fit(rows)
        self.assertEqual(model.interpret('umgekehrt beide'), (0, 0, 0, 1))

    def test_predictions_and_truth_separate(self):
        data = self.data()
        zeros = {k: np.zeros_like(v) for k, v in data.items()}
        a, b = task.run(data, data, 7), task.run(data, zeros, 7)
        for name in a['faelle']:
            for model in a['faelle'][name]:
                self.assertEqual(a['faelle'][name][model]['deutung'], b['faelle'][name][model]['deutung'])
        self.assertLess(b['faelle']['nand']['vorschlag']['gruppen'], 67)
        self.assertEqual(b['faelle']['unbekannt']['vorschlag']['weg'], 0)

    def test_validation(self):
        x = self.data()
        for bad in ({'flower': np.zeros(39, dtype=int), 'film': x['film']},
                    {'flower': np.zeros(53), 'film': x['film']},
                    {'flower': x['flower'], 'film': np.full(67, 11)}):
            with self.assertRaises(ValueError):
                task.run(bad, x, 0)
        with self.assertRaises(ValueError):
            task.run(x, {'flower': x['flower'][:-1], 'film': x['film']}, 0)

if __name__ == '__main__':
    unittest.main()
