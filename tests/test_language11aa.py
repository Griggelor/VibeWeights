import unittest
try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    from vibeweights.language11aa import Student, SentenceStudent, question, answer_with_question


@unittest.skipIf(np is None, 'optional NumPy')
class LanguageTest(unittest.TestCase):
    def test_context_and_unknown(self):
        s = Student()
        s.observe(0, ['gleich'], 0)
        s.observe(1, ['gleich'], 1)
        self.assertEqual(s.choose(0, ['gleich']), 0)
        self.assertEqual(s.choose(1, ['gleich']), 1)
        self.assertIsNone(s.choose(None, ['gleich']))
        self.assertIsNone(s.choose(0, ['fremd']))
        s.observe(0, ['gleich'], 1)
        self.assertIsNone(s.choose(0, ['gleich']))
        self.assertEqual(Student(s.state()).state(), s.state())

    def test_sentence_uses_outcomes_and_restarts(self):
        s = SentenceStudent()
        for _ in range(60):
            s.observe('Garten', ['halte'], [.1, .9], True)
        self.assertEqual(s.choose('Garten', ['halte']), 1)
        self.assertIsNone(s.choose(None, ['halte']))
        self.assertIsNone(s.choose('Garten', ['unbekannt']))
        self.assertEqual(SentenceStudent(s.state()).state(), s.state())
        previous = s.state()
        s.observe('Garten', ['halte'], [.5, .5], True)
        self.assertEqual(s.state(), previous)

    def test_question_and_combination(self):
        s = Student()
        s.observe(0, ['a'], 0)
        s.observe(0, ['b'], 0)
        self.assertEqual(s.choose(0, ['a', 'b']), 0)
        p = np.array([[0, 0], [1, 0]], dtype=bool)
        self.assertEqual(question(p), 1)
        self.assertEqual(answer_with_question(s, 0, ['a'], p, False)[0], 1)
        self.assertIsNone(question(np.zeros((3, 2))))


if __name__ == '__main__':
    unittest.main()
