import sys
import unittest
from pathlib import Path
from unittest.mock import patch

try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
    from vibeweights.course11ak import Pupil, schedule, withdraw
    from vibeweights import roles11ak as roles, questions11ak
    from connect11ak import connected, components
    from material11ak import vector
    import grip11ak


@unittest.skipIf(np is None, 'numpy is optional')
class CourseTests(unittest.TestCase):
    def test_equal_initial_row_budget_and_resume(self):
        fixed = Pupil('private', 7)
        for mode in ('gain', 'error', 'open', 'shared'):
            pupil = Pupil(mode, 7)
            np.testing.assert_array_equal(pupil.p[:96], fixed.p)
            pupil.loss[:] = [.4, .9, .1]
            pupil.allocate()
            if mode != 'shared':
                self.assertEqual(len(pupil.active(1)), 22 if mode == 'open' else 19)
            self.assertTrue(pupil.equal(Pupil.load(pupil.save())))

    def test_linked_source_removed_before_remapping(self):
        train = [(np.arange(64)[:, None], np.arange(64))]*3
        plan = schedule(2, train)
        kept, mapped, data, removed = withdraw(plan, train, [i%4 for i in range(64)])
        self.assertEqual(removed, 16)
        self.assertEqual(kept[2], plan[2])
        for a,b in zip(kept[1], mapped[1]):
            self.assertFalse(any(i%4 == 0 for i in a))
            np.testing.assert_array_equal(a, data[1][1][b])

    def test_teaching_grid_and_every_split_keep_duplicate_pairs_together(self):
        y = [np.repeat(np.arange(6), 16)]*3
        for d in (0, 1):
            _, _, folds, code = roles.examples(52, d, y, False)
            exam = roles.examples(52, d, y, True)[3]
            self.assertEqual((len(set(code)), len(set(exam))), (24, 12))
            self.assertFalse(set(code) & set(exam))
            for split in (folds, connected(code, 1)):
                self.assertEqual(len(set(zip(code, split))), 24)
            for i in range(3):
                self.assertEqual(components(code[connected(code, 1) != i]), 1)

    def test_swapping_symmetric_observations_cannot_change_predictions(self):
        x = np.eye(6)
        y = np.roll(x, 1, 0)
        model, _ = roles.fit('symmetric', x, y, np.arange(6))
        np.testing.assert_array_equal(roles.predict('symmetric', model, x, y),
                                      roles.predict('symmetric', model, y, x))

    def test_factor_generalizes_to_missing_cells(self):
        a,b = np.indices((6,6)).reshape(2, -1)
        use = (a+b)%3 != 0
        x,y = np.eye(6)[a], np.eye(6)[b]
        label = np.where((a < 3) == (b%2 == 1), 1., -1.)
        model, _ = roles.fit('factor', x[use], y[use], label[use])
        self.assertEqual(roles.hits('factor', model, x[~use], y[~use], label[~use]), 12)

    def test_person_independent_features(self):
        x = np.random.default_rng(411).normal(size=(3,3,128))
        np.testing.assert_allclose(vector(x[:1]), vector(x)[:1])
        self.assertEqual(vector(x).shape, (3,512))

    def test_camera_gaps_and_episode_boundaries(self):
        ids = np.repeat(np.arange(50), 200)
        frames = np.tile(np.arange(200), 50)
        rows = grip11ak.windows(ids, frames)
        for name, i in rows:
            self.assertEqual(ids[i-12], ids[i+12])
            self.assertEqual(name.startswith('new'), ids[i] >= 35)
            if name in ('train', 'new_early'):
                self.assertLess(frames[i+12], 120)
            else:
                self.assertGreaterEqual(frames[i-12], 120)
        frames[101] += 1
        with self.assertRaises(ValueError):
            grip11ak.windows(ids, frames)

    def test_camera_reranking_ignores_actor_and_class(self):
        rng = np.random.default_rng(800)
        group = [(i, i, *rng.integers(0, 255, (2,29,48,64), dtype=np.uint8)) for i in range(6)]
        def match(items):
            with patch.object(questions11ak, 'episodes', return_value={'cal':group, 'test':items}):
                return questions11ak.competing_views(None, None)
        self.assertEqual(match(group), match([(0, 0, *r[2:]) for r in group]))

    def test_gain_and_error_choose_different_subjects_on_same_evidence(self):
        from vibeweights.course11ak import teach
        train = [(np.zeros((64,512)), np.zeros(64,int))]*3
        plan = schedule(1, train)
        def first(mode):
            values = iter([1., .2, 2., 1.9, .8, .7]*4)
            chosen = []
            class EndBlock(Exception):
                pass
            def record(pupil):
                chosen.append(int(np.argmax(pupil.loss)))
                raise EndBlock
            with patch.object(Pupil, 'update', return_value=None), \
                 patch.object(Pupil, 'allocate', record), \
                 patch.object(Pupil, 'error', side_effect=values), self.assertRaises(EndBlock):
                teach(mode, 1, train, train, plan)
            return chosen
        self.assertEqual(first('gain'), [0])
        self.assertEqual(first('error'), [1])

    def test_perfect_perception_makes_teacher_exact(self):
        from oracle11ak import attribution
        y = [np.repeat(np.arange(6), 16)]*3
        p = [np.eye(6)[v] for v in y]
        for r in attribution(88, y, y, p, p).values():
            self.assertEqual(r['both_recognized'], 256)
            self.assertEqual(r['oracle'], 256)
            self.assertEqual(r['incidental'], 0)
            self.assertEqual(r['real'], r['corrected_exam'])
            self.assertEqual(r['real'], r['corrected_teaching'])
