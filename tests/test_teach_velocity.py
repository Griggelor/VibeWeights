import unittest
from teach_velocity import Classroom


class TeacherTests(unittest.TestCase):
    def test_isolation(self):
        def answer(p):
            return dict(text="hypothesis")
        a, b = Classroom("negative"), Classroom("positive")
        self.assertEqual(a.step("predict",answer), b.step("predict",answer))
        self.assertIn("velocity -2.", a.step("/observe 0 2",answer)["text"])
        self.assertIn("velocity 2.", a.step("/observe 0 2 reverse",answer)["text"])
        self.assertIn("hypothesis", a.step("why?",answer)["prompt"])
        a.step("/reset",answer)
        self.assertNotIn("hypothesis", a.step("why?",answer)["prompt"])
        with self.assertRaises(ValueError):
            a.step("/observe 1 -2",answer)

    def test_no_partial_turn(self):
        room = Classroom("positive")
        def full(p):
            raise ValueError("full")
        with self.assertRaises(ValueError):
            room.step("predict",full)
        self.assertEqual(room.history, [])
