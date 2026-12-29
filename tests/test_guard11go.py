"""Independent GO tests for action identity, visibility and paired donors."""
from random import Random
from unittest import TestCase
from unittest.mock import patch

from scripts import cross11go as lab
from vibeweights import cross11go as go


class Application(TestCase):
    def test_projection_cannot_replace_an_earlier_coordinate(self):
        for words in (('wartung', 'wartung'), ('wartung', 'betrieb', 'wartung')):
            with self.assertRaises(ValueError):
                go.project([1]*(len(words)-1)+[-1], words)

    def test_both_isolated_paths_reject_numeric_aliases_before_use(self):
        original = lab.isolated
        for bad_call, convert in ((1, bool), (2, float)):
            count = 0

            def contaminated(jobs):
                nonlocal count
                count += 1
                plans = original(jobs)
                if count == bad_call:
                    plans[-1][-1] = convert(plans[-1][-1])
                return plans

            with patch.object(lab, 'isolated', contaminated), patch.object(lab, 'measured') as measure:
                with self.assertRaises(ValueError):
                    lab.run([30000, 30001], [30192])
                measure.assert_not_called()
                self.assertEqual(count, bad_call)

    def test_no_purchase_on_a_malformed_last_head(self):
        valid = [[0]*8 for _ in lab.ARMS]
        for last in ([0]*7, [0]*7+[True], [0]*7+[-1], [0]*7+[1]):
            with patch.object(lab.gg, 'apply') as charged, self.assertRaises(ValueError):
                lab.measured(None, 30192, (1, 1, 2, 4), valid[:-1]+[last])
            charged.assert_not_called()

    def test_shared_conflict_and_independent_worlds_really_reach_the_teacher(self):
        # Check the supplier's preference and observed label before any
        # coefficient is formed. A copy must not consume extra examples.
        seed = 30192
        copies = lab.gg.hosts()
        head, _ = lab.models()
        original = lab.gg.apply
        conflict = Random(f'go-bad-{seed}').choice(lab.WORDS)
        for index in range(3):
            source_seed = 100000+3*seed+index
            observed = []

            def trace(host, role, case, action, exam):
                self.assertFalse(exam)
                actual, visible = original(host, role, case, action, exam)
                j = ('geprueft', 'freigegeben').index(action)
                right = case.sizes[j] if case.truth[j] else 0
                self.assertEqual((actual, visible), (right, sum(case.visibility[j][:right])))
                observed.append((case.hot, case.sizes, action, case.truth))
                return actual, visible

            cached = {}
            for world in lab.WORLDS:
                observed.clear()
                with patch.object(lab.gg, 'apply', trace):
                    direct = lab.donor(copies[source_seed % 2], seed, world, index, head, {})
                self.assertEqual(len(observed), 24)
                reuse = lab.donor(copies[source_seed % 2], seed, world, index, head, cached)
                self.assertEqual(reuse, direct)
                for i, (hot, sizes, action, truth) in enumerate(observed):
                    w = lab.WORDS[i % 4]
                    parent = source_seed if world == 'independent' else seed
                    prior = Random(f'gg2-need-{parent}-{w}').randrange(2)
                    if world == 'conflict' and w == conflict:
                        prior = 1-prior
                    noise = Random(f'gg2-{source_seed}-{w}-{i//4}-False')
                    self.assertEqual(hot, (prior+(noise.randrange(8) == 0)) % 2)
                    self.assertTrue(sizes[hot] > sizes[1-hot])
                    self.assertEqual(truth, tuple(noise.randrange(4) > 0 for _ in range(2)))
