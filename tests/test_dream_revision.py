import unittest
from vibeweights.dream_revision import review


class RevisionTest(unittest.TestCase):
    def test_project_and_retract(self):
        old = sum((i&1)<<i for i in range(64))
        rows = [('010000',1),('000001',1)]
        proposal = review(old,rows)
        self.assertEqual(proposal.axes,(5,))
        self.assertEqual(proposal.wrong,('010000',))
        self.assertEqual(proposal.proposal,2**64-1)
        self.assertEqual(len(proposal.extrapolated),31)
        self.assertNotIn('010000',proposal.extrapolated)
        self.assertEqual(proposal,review(old,reversed(rows)))
        corrected = review(old,rows+[('100000',0)])
        self.assertTrue(corrected.conflicts)
        self.assertEqual((corrected.proposal,corrected.extrapolated),(old,()))

    def test_no_phantom_variations(self):
        out = review(1,[('000000',0)])
        self.assertEqual(out.axes,tuple(range(6)))
        self.assertFalse(out.extrapolated)
        self.assertEqual(out.proposal,0)
        for missing in ([],[('000000',False)],[('000000',0)]*2):
            with self.assertRaises(ValueError):
                review(1,missing)
