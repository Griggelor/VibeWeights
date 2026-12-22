"""Development probes for teaching, abstention and independent scoring."""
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
    import methods11ai as task
    from vibeweights.methods11ai import ExampleMethod


@unittest.skipIf(np is None, 'optional NumPy')
class MethodsTests(unittest.TestCase):
    def data(self):
        return {'flower': np.arange(80) % 5, 'film': np.arange(385) % 11}

    def test_examples_transfer_and_reject_ambiguity(self):
        m = ExampleMethod().fit(task.demos())
        self.assertEqual(m.interpret('bitte teste gemeinsam jetzt'), task.TABLES['and'])
        self.assertEqual(m.interpret('bitte pruefe irgendeine jetzt'), task.TABLES['or'])
        self.assertIsNone(m.interpret('unbekannt'))
        self.assertIsNone(m.interpret('anders gemeinsam'))
        with self.assertRaises(ValueError):
            ExampleMethod().fit([('a', 0, 0, 0)])
        with self.assertRaises(ValueError):
            ExampleMethod().fit(task.demos() + [('pruefe anders', 0, 0, 1)])

    def test_reteaching_changes_condition_from_examples(self):
        rows = [(phrase, a, b, int(a == b)) for phrase in ('teste neu', 'pruefe anders')
                for a in (0, 1) for b in (0, 1)]
        model = ExampleMethod().fit(rows)
        self.assertEqual(model.interpret('bitte teste anders'), (1, 0, 0, 1))
        self.assertEqual(model.branch(model.interpret('bitte teste anders'), 1, 1), 1)

    def test_held_out_conditions_and_baselines(self):
        x = self.data()
        result = task.run(x, x)
        for name in ('bekannt', 'umformuliert', 'neue_bedingung', 'neue_komposition'):
            self.assertEqual(result['faelle'][name]['beispiele']['gesamt'], 385)
        self.assertEqual(result['faelle']['bekannt']['schluessel']['gesamt'], 385)
        self.assertEqual(result['faelle']['umformuliert']['schluessel']['enthaltung'], 385)
        self.assertEqual(result['faelle']['neue_bedingung']['pt11ah']['deutung'], 0)
        self.assertLess(result['faelle']['neue_bedingung']['pt11ah']['gesamt'], 385)
        self.assertLess(len(json.dumps(result, ensure_ascii=False)), 3000)

    def test_compensating_errors_never_count_as_full_success(self):
        gold = {'flower': np.zeros(80, dtype=int), 'film': np.zeros(385, dtype=int)}
        pred = {'flower': np.full(80, 2, dtype=int), 'film': np.full(385, 2, dtype=int)}
        r = task.run(pred, gold)['faelle']['bekannt']['beispiele']
        self.assertEqual(r['weg'], 385)
        self.assertEqual(r['gruppen'], 0)
        self.assertEqual(r['gesamt'], 0)

    def test_truth_does_not_change_interpretation_and_validation(self):
        x = self.data()
        other = {k: np.zeros_like(v) for k, v in x.items()}
        a, b = task.run(x, x), task.run(x, other)
        for case in a['faelle']:
            for method in a['faelle'][case]:
                self.assertEqual(a['faelle'][case][method]['deutung'], b['faelle'][case][method]['deutung'])
        with self.assertRaises(ValueError):
            task.run({'flower': np.zeros(80), 'film': x['film']}, x)
        with self.assertRaises(ValueError):
            task.run(x, {'flower': x['flower'], 'film': np.full(385, 11)})


if __name__ == '__main__':
    unittest.main()
