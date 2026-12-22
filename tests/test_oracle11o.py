import unittest

from oracle11o import solve, verify


class Oracle11OTests(unittest.TestCase):
    def test_signed_sequential_register_updates(self):
        meanings = {'flirnt': 1, 'glumpft': -1}
        text = ('Stand Rot 10. Stand Blau 6. Stand Grün 4. '
                'Falls Rot ab 7, flirnt Blau um 4. '
                'Falls Blau ab 9, glumpft Grün um 2. Ziel Grün mindestens 2.')
        self.assertEqual(solve(text, meanings), (1, 1))

    def test_alternate_clause_order(self):
        meanings = {'flirnt': 1, 'glumpft': -1}
        text = ('Mindestens 2 Ziel Grün. 4 Stand Grün. 6 Stand Blau. 10 Stand Rot. '
                'Ab 7 falls Rot, um 4 flirnt Blau. Ab 9 falls Blau, um 2 glumpft Grün.')
        self.assertEqual(solve(text, meanings), (1, 1))


if __name__ == '__main__':
    unittest.main()
