"""Small synthetic clouds with known geometry for PT11F7."""
from math import hypot, sqrt
import unittest

from vibeweights.direction11f import construct, missing, project


def box(x, y, z):
    return [(x if i&1 else -x, y if i&2 else -y, z if i&4 else -z, 1.)
            for i in range(32)]


class DirectionTests(unittest.TestCase):
    def test_rotated_plane_independent_of_menu_order(self):
        points = [(a/4, b/4, (a+2*b)/12, 1.) for a in range(-4,4) for b in range(-2,2)]
        normal = missing(points)
        self.assertEqual(normal, tuple(round(v/sqrt(14), 10) for v in (-1,-2,3)))
        self.assertEqual(normal, missing(points[::-1]))
        self.assertAlmostEqual(hypot(*normal), 1., places=9)
        self.assertLess(max(abs(project(x, normal)) for x in points), 1.e-9)

    def test_first_index_breaks_equal_pivots_and_norms(self):
        points = [(a/4, a/4, b/4, 1.) for a in range(-4,4) for b in range(-2,2)]
        c = round(1/sqrt(2), 10)
        self.assertEqual(missing(points), (c,-c,0.))
        # Equal strongest cross products point either along X or Y.
        self.assertEqual(missing(box(.1,.1,1.)), (0.,1.,0.))

    def test_uncentered_moments_and_thresholds(self):
        points = box(.5, sqrt(.02), 0.)
        self.assertEqual(missing(points), (0.,0.,1.))
        self.assertIsNone(missing(box(.5,sqrt(.02)-1.e-10,0.)))
        self.assertIsNone(missing(box(0.,0.,1.)))
        self.assertIsNone(missing(box(.7,.7,.7)))
        # A nonzero constant component has zero variance but positive second moment.
        self.assertIsNone(missing([(x,y,.2,b) for x,y,_,b in box(.5,.7,0.)]))
        self.assertEqual(missing(box(.5,.7,.15)), (0.,0.,1.))

    def test_construct_replaces_component_before_rescaling(self):
        point = (.25,-.25,.875,1.)
        self.assertEqual(construct(point,(0.,0.,1.),-.5), (.25,-.25,-.5,1.))
        self.assertEqual(construct(point,(0.,0.,1.),-1.25), (.2,-.2,-1.,1.))
        axis = (.6,.8,0.)
        normal = (-.8,.6,0.)
        made = construct(point,axis,.5)
        self.assertAlmostEqual(project(made,axis),.5)
        self.assertAlmostEqual(project(made,normal),project(point,normal))
        self.assertEqual(made[2:],point[2:])
        self.assertEqual(construct(point,axis,.5),construct(point,(-.6,-.8,0.),-.5))

    def test_rejects_bad_axis_t_and_point(self):
        point = (1.,0.,0.,1.)
        axis = (1.,0.,0.)
        for bad in (None, (1.,0.), (1.,0.,0.,1.), (1.,1.,0.), (0.,0.,0.),
                    (1.+2.e-8,0.,0.), (float("nan"),0.,0.), (True,0.,0.)):
            with self.subTest(axis=bad), self.assertRaises(ValueError):
                construct(point,bad,.5)
        for t in (True, 1.801, -1.801, float("inf"), float("nan"), None):
            with self.subTest(t=t), self.assertRaises(ValueError):
                construct(point,axis,t)
        with self.assertRaises(ValueError):
            missing([point]*31)
        for bad in ((point,0), (0.,0.,1.,True), (0.,2.,1.,1.), (0.,0.,float("nan"),1.)):
            with self.subTest(point=bad), self.assertRaises(ValueError):
                missing([point]*31+[bad])
