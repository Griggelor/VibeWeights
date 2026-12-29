"""GS prices, attribution, visible-only calibration and end-to-end withdrawal."""
from dataclasses import replace
from unittest import TestCase
from unittest.mock import patch

from scripts import inquiry11gs as lab
from vibeweights import inquiry11gs as gs


class Inquiry(TestCase):
    def setUp(self):
        self.state = gs.State((0,3,-4,2),(0,2,2,2),((-6,2,-1,1),),(4,1,1,2))
        self.model = {k:[0]*width for k,width in gs.WIDTH.items()}

    def test_illegal_values_cannot_issue_quotes(self):
        for bad in (dict(local=(1,3,-4,2)),dict(counts=(False,2,2,2)),dict(offers=([0]*4,)),
                    dict(demand=(1,1,1,0)),dict(offers=((0,0,0,5000001),))):
            with self.assertRaises(ValueError):
                replace(self.state,**bad)
        with self.assertRaises(ValueError):
            gs.best(self.state,self.model,False)
        self.model['check'][1] = True
        with self.assertRaises(ValueError):
            gs.quotes(self.state,self.model)

    def test_malformed_calibration_features_cannot_train_a_policy(self):
        for row in (((True,)*12,2),([1]*12,2),((1,)*12,False),((1,)*11,0),((1,)*12,)):
            with self.assertRaises(ValueError):
                gs.fit([row],12)

    def test_competing_bids_and_exact_budget(self):
        self.assertEqual(gs.best(self.state,self.model).kind,'skip')
        self.model['check'][0] = 9
        self.model['one'][0] = 2
        self.model['import'][0] = 3
        self.model['gate'][12+3] = 1
        self.assertEqual(gs.best(self.state,self.model,0).kind,'skip')
        self.assertEqual(gs.best(self.state,self.model,1).kind,'import')
        plan = gs.best(self.state,self.model)
        self.assertEqual((plan.kind,plan.index,plan.value),('check',0,36))
        for visible,accepted in ((0,None),(3,0),(5,None)):
            own = (1,3,-4,2)
            result,slot = gs.execute(self.state,self.model,plan,visible,own)
            self.assertEqual(slot,accepted)
            self.assertEqual(result[0],1 if slot is None else -6)
        for shown,own in ((None,self.state.local),(True,self.state.local),(2,(0,3,7,2))):
            with self.assertRaises(ValueError):
                gs.execute(self.state,self.model,plan,shown,own)

    def test_correction_under_an_occupied_slot(self):
        layer = gs.Layer(self.state.local,0,-6)
        new = layer.learn((5,3,-4,-1))
        self.assertEqual(new.apply(),(-6,3,-4,-1))
        self.assertEqual(new.withdraw(0).apply(),(5,3,-4,-1))
        self.assertEqual(layer.withdraw(0).apply(),self.state.local)
        for slot in (False,3):
            with self.assertRaises(ValueError):
                new.withdraw(slot)

    def test_paid_random_targets_only_and_no_hidden_scores(self):
        copies, head = lab.gg.hosts(), lab.gg2()
        reference = lab.calibration(copies,head,[30576])
        original = lab.gg.apply
        targets = []
        def hidden(school,role,case,action,exam):
            hits,visible = original(school,role,case,action,exam)
            if exam:
                targets.append((case.item,action))
            return 500-hits,visible
        with patch.object(lab.gg,'apply',hidden):
            observed = lab.calibration(copies,head,[30576])
        self.assertEqual(reference,observed)
        self.assertEqual(len(targets),4*8)
        self.assertEqual(len(set(w for w,_ in targets)),8)

    def test_staged_restart(self):
        report = lab.run([30576,30577],[30768,30769],[30960])
        self.assertEqual(report['samples']['one'],2*4*8)
        for _,name,_,action,totals in report['rows']:
            self.assertLessEqual(action[2],2)
            if name == 'absent':
                self.assertEqual(totals[8],totals[9])
            for _,right,_,gained,dropped in totals:
                self.assertEqual(right+ dropped-gained,totals[0][1])
        with self.assertRaises(ValueError):
            lab.run([30576],[30576],[30960])
