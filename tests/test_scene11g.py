"""Small classroom fixtures for the PT11G question channel."""
import math
from random import Random
import unittest
from unittest.mock import Mock, call

from vibeweights import scene11g as scene


class SceneTests(unittest.TestCase):
    def setUp(self):
        self.own = [(-i/32., -.5, .01, 1.) for i in range(32)]
        self.extra = [(-1., -i/8., .99, 1.) for i in range(8)]
        self.p, self.q = [.5]*32, [.5]*8

    def test_capacity_includes_boundary_and_rejects_malformed_signals(self):
        self.assertTrue(scene.feasible((.3, -1., 1., 1.)))
        self.assertTrue(scene.feasible((-1., -1., -1., 1.)))
        for bad in ((math.nextafter(.3, 1.), -1., 1., 1.), (1., 1., -1., 1.),
                    (-2., 0., 0., 1.), (False, 0., 0., 1.), (0., 0., 0., True),
                    (0., 0., 0., 0.), (0., 0., 0., 1., 0), (0., 0., 0.),
                    (math.nan, -.5, .1, 1.), [0., 0., 0., 1.], None):
            with self.subTest(bad=bad):
                self.assertFalse(scene.feasible(bad))

    def test_draw_checks_capacity_after_restriction(self):
        stream = Mock()
        stream.uniform.side_effect = [1., 1., 1., .07, .1, 1.]
        # The second draw fits only after restricting the third coordinate.
        self.assertEqual(scene.draw(stream, 2), (.07, .1, .1, 1.))
        self.assertEqual(stream.uniform.call_args_list, [call(-1., 1.)]*6)
        stream.uniform.side_effect = [0., .1, float("inf")]
        with self.assertRaises(ValueError):
            scene.draw(stream, 2)

    def test_axis_and_offer_order_are_local(self):
        self.assertEqual(scene.missing(self.own), 2)
        self.assertIsNone(scene.missing([(a, 0., c, d) for a, _, c, d in self.own]))
        self.assertIsNone(scene.missing([(a, b, -.5, d) for a, b, _, d in self.own]))
        self.assertEqual(scene.offer(self.own, None), list(range(8)))
        self.assertEqual(scene.offer(self.own, 0), list(range(24, 32)))
        self.own[31] = (-31/32., -.5-1.e-14, .01, 1.)
        self.assertEqual(scene.offer(self.own, 1), list(range(8)))

    def test_generation_changes_only_requested_amount_and_fits(self):
        r = Random(31)
        for axis in range(3):
            pool = [scene.draw(r, axis) for _ in range(32)]
            generated = scene.candidates("make", pool, [], axis)
            for i, point in enumerate(generated):
                self.assertTrue(scene.feasible(point))
                x = pool[i]
                self.assertEqual(point[:axis]+point[axis+1:], x[:axis]+x[axis+1:])
                if i % 2:
                    self.assertTrue(point[axis] == 1. or
                                    abs(math.fsum(point[:3])-.3) < 2.e-10)
                else:
                    self.assertEqual(point[axis], -1.)
        self.assertEqual(scene.candidates("make", self.own, [], 2)[1][2], .83125-1.e-10)

    def test_overflow_selected_and_left_for_teacher_to_refuse(self):
        points = scene.choose("mix", self.own, self.extra, 2, self.p, self.q)
        self.assertEqual(points[:3], self.own[:3])
        self.assertEqual(points[3:], [(x, y, .99, 1.) for x, y, _, _ in self.own[:3]])
        self.assertEqual(sum(map(scene.feasible, points)), 3)

    def test_local_and_foreign_uncertainty_are_ranked_separately(self):
        p = [i/32. for i in range(32)]
        q = [.9, .53, .9, .52, .9, .51, .9, .9]
        self.assertEqual(scene.choose("own", self.own, [], None, p, p), self.own[13:19])
        self.assertEqual(scene.choose("peer", self.own, self.extra, None, p, q),
                         self.own[15:18]+self.extra[1:6:2])

    def test_no_axis_and_repeated_constructions_do_not_repeat_questions(self):
        for source in ("mix", "make"):
            self.assertEqual(scene.candidates(source, self.own, self.extra, None),
                             self.own[:8])
            self.assertEqual(scene.choose(source, self.own, self.extra, None, self.p, self.q),
                             self.own[:6])
        # Every constructed candidate is (-1., -.5, .99, 1.).
        pool = [(-1., -.5, i/32., 1.) for i in range(32)]
        self.assertEqual(scene.choose("mix", pool, self.extra, 2, self.p, self.q),
                         pool[:5]+[(-1., -.5, .99, 1.)])

    def test_all_observations_and_predictions_checked_before_ranking(self):
        for bad in ((1., 1., 1., 1.), self.own[0], (0., 0., 0., False)):
            pool = self.own[:-1]+[bad]
            with self.assertRaises(ValueError):
                scene.missing(pool)
            with self.assertRaises(ValueError):
                scene.offer(pool, None)
            with self.assertRaises(ValueError):
                scene.choose("own", pool, [], None, self.p, self.p)
        for bad in (False, -1., 1.1, math.nan, math.inf, (.5, 1)):
            with self.assertRaises(ValueError):
                scene.choose("mix", self.own, self.extra, 2, self.p, self.q[:-1]+[bad])
        for axis in (True, 1., -1, 3):
            with self.assertRaises(ValueError):
                scene.candidates("own", self.own, [], axis)
        with self.assertRaises(ValueError):
            scene.choose("own", self.own, [], None, self.p, self.q)
        with self.assertRaises(ValueError):
            scene.candidates("mix", self.own, [], 2)
        with self.assertRaises(ValueError):
            scene.candidates("unknown", self.own, self.extra, 2)
        with self.assertRaises(ValueError):
            scene.candidates("make", self.own, self.extra[:-1]+[(1., 1., 1., 1.)], 2)
