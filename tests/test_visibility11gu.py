"""GU coupled worlds, decoupled forecasts and paid-information boundary."""
from fractions import Fraction as F
from unittest import TestCase
from unittest.mock import patch

from scripts import visibility11gu as lab
from vibeweights import visibility11gu as gu


class Visibility(TestCase):
    def test_exact_independence_and_coupling_before_sampling(self):
        for p,q in ((2,4),(4,2),(4,4),(4,3)):
            pairs = [lab.sample(u,p,q) for u in range(25)]
            self.assertEqual(sum(a for a,_ in pairs),5*p)
            self.assertEqual(sum(b for _,b in pairs),5*q)
            self.assertEqual(sum(a*b for a,b in pairs),p*q)
            self.assertEqual([a*b for a,b in pairs],[all(lab.sample(u,q,p)) for u in range(25)])

    def test_unavailable_and_observed_zero(self):
        counts = (2,1,0,0,3,1,0,0)
        missing = gu.Report((True,True,False,False)+(True,)*4,counts)
        full = missing.blind()
        self.assertEqual(gu.estimate((missing,))[0],(F(1,2),F(3,4)))
        self.assertEqual(gu.estimate((full,))[0],(F(5,6),F(1,2)))
        self.assertEqual(gu.decide((missing,))[1][1],gu.decide((full,))[1][1])
        self.assertNotEqual(gu.decide((missing,))[1][0],gu.decide((full,))[1][0])
        for flags,values in (((True,)*7,counts),((True,)*8,(False,)*8),
                             ((False,)*8,counts),((1,)*8,counts),((True,)*8,list(counts))):
            with self.assertRaises(ValueError):
                gu.Report(flags,values)

    def test_persistence_uses_only_strictly_prior_forecasts(self):
        sequence = tuple(gu.Report((True,)*8,(i%3,)*4+(1,)*4) for i in range(11))
        with patch.object(gu,'loss',wraps=gu.loss) as counted:
            gu.choose(sequence)
        calls = [c.args for c in counted.call_args_list]
        expected = []
        for j in range(7,11):
            for history in (sequence[j-4:j],sequence[:j]):
                expected.append((gu.estimate(history),sequence[j]))
        self.assertEqual(calls,expected)

    def test_paid_target_before_exam_and_hidden_outcome_not_an_input(self):
        copies = lab.gg.hosts()
        host = lab.ft.bind(copies[1],['test'])
        original = lab.gg.apply
        seen = []
        def hidden(school,role,case,action,exam):
            self.assertFalse(exam)
            seen.append((case.item,case.anchor,action))
            _,shown = original(school,role,case,action,exam)
            return 500,shown
        proposal = 0,1,1,0
        with patch.object(lab.gg,'apply',side_effect=hidden):
            observed = lab.teach(host,15761,proposal,(2,4))
        self.assertEqual(len(seen),8)
        self.assertEqual(len({(item,anchor) for item,anchor,_ in seen}),8)
        self.assertTrue(all(seen[i][0] != seen[4+i][0] and seen[i][2] != seen[4+i][2]
                            for i in range(4)))
        self.assertEqual(observed,lab.teach(host,15761,proposal,(2,4)))
        self.assertEqual(observed[0].counts,lab.teach(host,15761,proposal,(4,2))[0].counts)

    def test_untouched_controls_and_restart_in_real_host(self):
        data = lab.run([1])
        self.assertEqual(len(data['rows']),64)
        for t in range(16):
            stable,missing,wrong,shift = data['rows'][4*t:4*t+4]
            self.assertEqual(stable[3:9],shift[3:9])
            self.assertEqual(missing[5],wrong[5])
            self.assertEqual(missing[7]&2,wrong[7]&2)
            self.assertEqual(missing[8][1],wrong[8][1])
            self.assertEqual(stable[2] == shift[2],t<8)
        for name in data['summary'].values():
            self.assertEqual(name['right'][5],name['right'][6])
        with self.assertRaises(ValueError):
            lab.run([1,1])
