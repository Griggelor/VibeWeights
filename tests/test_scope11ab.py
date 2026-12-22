import unittest
try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
    from vibeweights.scope11ab import Student
    from trial_scope11ab import parse, FORMS, TEST_FORM, CONTEXTS, WORDS, lesson_stream, teach, materials, examine


@unittest.skipIf(np is None, 'optional NumPy')
class ScopeTest(unittest.TestCase):
    def test_controlled_forms_and_unknown(self):
        for form in (*FORMS, TEST_FORM):
            self.assertEqual(parse(form.format(c=CONTEXTS[2], v=WORDS[3])), (2, 3))
        with self.assertRaises(ValueError):
            parse('Für unbekannt: bitte halte.')

    def test_uninformative_feedback_and_local_revision(self):
        s = Student(1)
        before = s.probabilities(0, 0)
        s.observe(0, 0, [0, 0], 0)
        after = s.probabilities(0, 0)
        self.assertAlmostEqual(before[0], after[0], places=3)
        for _ in range(25):
            s.observe(0, 0, [0, 1], 1)
        self.assertGreater(s.probabilities(0, 0)[1], .8)
        for _ in range(60):
            s.observe(0, 0, [0, 1], 0)
        self.assertLess(s.probabilities(0, 0)[1], .2)

    def test_restart_withdrawal_and_counts(self):
        phases = lesson_stream(11521, 0)
        full = teach(11521, phases)
        prefix = teach(11521, phases, stop=1)
        self.assertEqual(full.state(), teach(11521, phases, state=prefix.state(), start=1).state())
        clean = teach(11521, phases, omit=(0, 0))
        prefix = teach(11521, phases, stop=1, omit=(0, 0))
        self.assertEqual(clean.state(), teach(11521, phases, state=prefix.state(), start=1).state())
        rel, exc, changed, omitted = materials(11521, 0)
        result = examine(full, rel, exc, changed, omitted, 2)
        for arm in result.values():
            self.assertEqual(sum(arm['all'].values()), 36)
            self.assertEqual(sum(arm['heldout'].values()), 6)
            self.assertEqual(sum(arm['changed'].values()), 6)
