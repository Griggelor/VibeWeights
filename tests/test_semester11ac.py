import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
try:
    import numpy as np
except ImportError:
    np = None
else:
    from vibeweights.semester11ac import Student
    from trial_semester11ac import (ARMS, CHECKPOINTS, ENTITIES, FORMS, TEST_FORM,
                                    examine, lessons, materials, parse, sentence, teach)

@unittest.skipIf(np is None, "optional NumPy")
class SemesterTest(unittest.TestCase):
    def test_templates_and_unknown(self):
        for form in (*FORMS, TEST_FORM):
            self.assertEqual(parse(sentence(form, 1, 2, 0)), (1, 2, 0))
        with self.assertRaises(ValueError):
            parse('Unbekannt arbeitet; Hinweis hell.')
        with self.assertRaises(ValueError):
            parse('Alma arbeitet liegt; Hinweis hell.')

    def test_online_learning_revision_and_local_baseline(self):
        student = Student()
        self.assertIsNone(student.predict(0, 0, 0, 'local'))
        for _ in range(25):
            student.observe(0, 0, 0, 2)
        self.assertEqual(student.predict(0, 0, 0, 'local'), 2)
        for _ in range(50):
            student.observe(0, 0, 1, 3)
        for arm in ARMS:
            self.assertEqual(student.predict(0, 0, 1, arm), 3)

    def test_curriculum_and_replay(self):
        events = lessons(7, False)
        self.assertEqual(len(events), 384)
        self.assertEqual(CHECKPOINTS, (0, 64, 128, 192, 256, 320, 384))
        before, after, changed = materials(7, False)
        for i, (text, target) in enumerate(events):
            r, s, _ = parse(text)
            self.assertLess(r, 2)
            self.assertLess(s, 6)
            self.assertEqual(target, (before if i < 192 else after)[r, s])
        whole = teach(events, omit=0)
        prefix = teach(events, stop=192, omit=0)
        self.assertEqual(whole.state(), teach(events, start=192, state=prefix.state()).state())
        for arm, groups in examine(whole, after, changed).items():
            for group, n in [('known', 12), ('stable', 8), ('changed', 4), ('two_step', 12), ('new_topic', 4), ('new_relation', 8)]:
                self.assertEqual(sum(groups[group].values()), n, (arm, group))

    def test_unseen_inputs_do_not_enter_lessons(self):
        for random_world in (False, True):
            before, after, _ = materials(13, random_world)
            self.assertTrue((before[:, 6:] >= 6).all())
            self.assertTrue((after[:, 6:] >= 6).all())
            events = lessons(13, random_world)
            pairs = {(parse(text)[0], parse(text)[1]) for text, _ in events}
            self.assertEqual(pairs, {(r, s) for r in range(2) for s in range(6)})


if __name__ == '__main__':
    unittest.main()
