"""Independent acquisition and revocation tests for the GZ..HP experiments."""
from dataclasses import replace
from itertools import product
from unittest import TestCase
from unittest.mock import patch

from scripts import transfer11gz as study
from vibeweights import transfer11gz as model


class GuardTest(TestCase):
    def test_followup_choice_has_no_access_to_future_purchases_or_exam(self):
        seed = 24512
        data = study.gp.materials(seed)
        own = study.history(data)
        market = study.packets(seed, 'aligned', data)
        w = max(data[2], key=data[2].get)
        pilot_keys = {(s, w) for s in 'AB'}
        # A trap on any body outside the current contract, even if its answer
        # would later be discarded. Listing the public offer keys is allowed.
        class Offers:
            def __iter__(self):
                return iter(reversed(tuple(market)))

            def __getitem__(self, key):
                if key not in pilot_keys:
                    raise AssertionError('unpaid access')
                return market[key]

        offers = Offers()
        pilot, features = study.inspect(study.begin(data, offers), own, offers)
        self.assertEqual(pilot.costs, (0, 0, 2, 0))
        self.assertEqual({row[:2] for row in pilot.deliveries}, pilot_keys)
        state, lessons, trace = study.course(data, pilot, own, offers, False)
        # Withhold the entire test and all subsequent lessons from the host.
        hidden = (*data[:5], None, None)
        other = study.course(hidden, pilot, own, offers, False)
        self.assertEqual(other, (state, lessons, trace))
        self.assertEqual(state.costs, (0, 8, 2, 0))
        self.assertEqual(features, model.scout(own[w], tuple(reversed(study.sources(pilot)[w]))))
        self.assertEqual(own, study.history(data))
        with self.assertRaisesRegex(AssertionError, 'unpaid'):
            study.course(hidden, pilot, own, offers, True)

    def test_only_one_executed_route_per_training_sample(self):
        executed = []
        original = study.course

        def watch(data, state, own, market, choice):
            output = original(data, state, own, market, choice)
            executed.append((choice, output[0].costs, len(bytes.fromhex(output[2]))))
            return output
        with patch.object(study, 'course', side_effect=watch):
            _, samples = study.train((24512, 24513))
        self.assertEqual(len(samples), 10)
        self.assertEqual({r[1] for r in samples}, {False, True})
        expected = [(buy, (0, 2, 8, 0) if buy else (0, 8, 2, 0), 2 if buy else 8)
                    for _, buy, _, _ in samples]
        self.assertEqual(executed, expected)

    def test_exact_disagreement_with_opposing_observations(self):
        space = model.Space(tuple(product((-1, 1), repeat=3)))
        # The contradictory first two contacts always cost one error.
        # The third enforces positive axis 2, leaving axis 1 evenly split.
        obs = (((1, 0, 0), 1), ((1, 0, 0), -1), ((0, 1, 0), 1))
        self.assertEqual(space.estimate(obs).row, (0, 4, 0))
        self.assertEqual(space.ask(obs, (), ((0, 1, 0), (1, 0, 0))), (1, 0, 0))
        self.assertEqual(space.estimate(obs[::-1]), space.estimate(obs))
        self.assertEqual(space.estimate(obs, ((0, 0, 0),)).likelihood, space.estimate(obs).likelihood)

    def test_nested_revocation_with_partial_coverage_and_conflicting_replacements(self):
        space = model.Space(tuple(product((-1, 1), repeat=3)))
        words = ('x', 'y')
        root = ('A', model.Head.build({'x': (1, 1, 1)}))
        other = ('B', model.Head.build({'x': (1, -1, 1), 'y': (1, -1, -1)}))
        mid = model.Pupil('M', (('x', (1, 0, 0), -1),), ('A', 'B'))
        tail = model.Pupil('T', (('x', (0, 1, 0), 1),), ('M',))
        last = model.Pupil('Z', (('y', (0, 0, 1), 1),), ('T', 'A'))
        tree = model.Lineage((root, other), (mid, tail, last))
        before = tree.compile(space, words)
        revised = tree.withdraw('A')
        # Reconstruct the surviving lessons by hand, without building any
        # comparison Lineage. No result computed on x can alter the y route.
        b = dict(other[1].weights)
        surviving = {}
        for w in words:
            row = b[w]
            for node in (mid, tail, last):
                lessons = tuple((x, y) for key, x, y in node.lessons if key == w)
                row = space.estimate(lessons, (row,)).row
            surviving[w] = row
        after = revised.compile(space, words)
        self.assertEqual(after, model.Head.build(surviving))
        self.assertEqual(dict(before.weights)['y'], surviving['y'])
        # Changing a withdrawn payload, including a cached variant, cannot
        # affect any surviving route. The control must actually depend on A.
        variants = [replace(tree, roots=(('A', model.Head.build({'x': v})), other))
                    for v in space.directions]
        self.assertGreater(len({graph.compile(space, words) for graph in variants}), 1)
        for graph in variants:
            self.assertEqual(graph.withdraw('A').compile(space, words), after)
        private = model.Head.build({'x': (0, 0, 0), 'y': (0, 0, 4)})
        self.assertEqual(revised.withdraw('T').compile(space, words), private)
        self.assertEqual(tree.compile(space, words), before)
