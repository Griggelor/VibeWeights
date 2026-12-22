"""Synthetic tests of private inherited-head continuation."""
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from heads11q import continue_heads, inputs
from tasks11q import batch
from vibeweights.method11m import Learner


class Pupil:
    def __init__(self):
        self.projection = [[.1, -.2, .3, .4]]
        self.heads = [Learner(), Learner()]

    def forecast(self, text):
        features = [{'bias': 1., 'number_0': float(text), 'peer': 0.} for _ in range(2)]
        values = [h.predict(x) for h, x in zip(self.heads, features)]
        return values, values


class Course:
    def __init__(self):
        self.pupil = Pupil()

    def save(self):
        return json.dumps([h.state() for h in self.pupil.heads], sort_keys=True)


def retention(pupil, past):
    out = {'combined': [], 'neural': []}
    for text, a, b in past:
        for name, pred in zip(out, pupil.forecast(text)):
            out[name].append(int(tuple(int(p >= .5) for p in pred) == (a, b)))
    return out


class HeadsTests(unittest.TestCase):
    def test_features_include_boundary_and_peer(self):
        pupil = Pupil()
        x = (7, 6, 9, -1, 2, 20, 10)
        result = inputs(pupil, x)
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]['boundary'], .8)
        self.assertEqual(result[0]['meaning_0'], -1.)
        self.assertEqual(result[0]['number_0'], 7/25)
        self.assertEqual(result[0]['peer'], 0.)

    def test_private_continuation_and_phase_accounting(self):
        live = Course()
        past = [('0', 0, 0), ('1', 1, 1)]
        old = retention(live.pupil, past)
        parent = live.save()
        worlds = ('classic', 'plus')
        train = {world: batch(i + 10, world, 'train', 48) for i, world in enumerate(worlds)}
        near = {world: batch(i + 20, world, 'near', 16) for i, world in enumerate(worlds)}
        result = continue_heads(live, past, old, train, near)
        json.dumps(result, allow_nan=False)
        self.assertEqual(parent, live.save())
        self.assertTrue(result['parent_unchanged'])
        self.assertEqual([p['world'] for p in result['phases']], list(worlds))
        for phase in result['phases']:
            self.assertEqual(phase['examples'], 48)
            self.assertEqual(phase['near_before']['total'], 16)
            self.assertEqual(phase['near_after']['total'], 16)
            for head in phase['heads']:
                self.assertEqual(head['examples_after'] - head['examples_before'], 48)
                self.assertGreater(head['changed_existing_weights'], 0)
                self.assertGreaterEqual(head['units_after'], head['units_before'])
            for change in phase['old'].values():
                self.assertEqual(change['after'], change['before'] - change['lost'] + change['gained'])

    def test_reject_stale_retention_and_different_worlds(self):
        live = Course()
        with self.assertRaises(ValueError):
            continue_heads(live, [('1', 1, 1)], {'combined': [0], 'neural': [0]}, {}, {})
        with self.assertRaises(ValueError):
            continue_heads(live, [], {'combined': [], 'neural': []}, {'plus': []}, {})


if __name__ == '__main__':
    unittest.main()
