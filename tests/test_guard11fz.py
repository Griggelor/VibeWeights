"""Cross-check FZ at receipt, revocation and isolated inference boundaries."""
from collections import Counter
import json
from unittest import TestCase
from unittest.mock import patch

from scripts import partial11fz as study
from vibeweights import partial11fz as fz
from vibeweights.assess11fa import pin


class TransferBoundaryTests(TestCase):
    def test_confirmed_receipt_cannot_be_changed_by_alias(self):
        contribution = ['A', (('wartung',6),)]
        with self.assertRaises(ValueError):
            fz.Receiver((('heute',1),('wartung',-5)),(contribution,))

    def test_exact_purchase_and_independent_overlapping_updates(self):
        class Source(dict):
            def __getitem__(self, key):
                reads.append(key)
                return super().__getitem__(key)
        reads = []
        donor = Source(wartung=9, betrieb=-4, einsatz=999, heute=987)
        local = {'wartung':-2, 'betrieb':1, 'einsatz':5, 'heute':0}
        requested = fz.request(local,('wartung','einsatz','betrieb'),2)
        self.assertEqual(requested,('betrieb','wartung'))
        payload = fz.packet(donor,requested)
        self.assertCountEqual(reads,requested)
        self.assertEqual(json.loads(payload)[1],[['betrieb',-4],['wartung',9]])
        base = fz.Receiver(fz.rows(local))
        approval = base.approval('A',payload)
        current = base.add('A',requested,payload,approval)
        with self.assertRaises(ValueError):
            base.add('alias',requested,payload,approval)
        with self.assertRaises(ValueError):
            fz.Receiver(fz.rows(dict(local,heute=5))).add('A',requested,payload,approval)
        with self.assertRaises(ValueError):
            fz.Receiver(base.local,owner='other').add('A',requested,payload,approval)
        # Same owner and same materialized weights, but a different revision.
        retired = current.remove('A')
        self.assertEqual(retired.head(),base.head())
        with self.assertRaises(ValueError):
            retired.add('X',requested,payload,base.approval('X',payload))
        before = current.pack()
        donor.clear()
        later = fz.packet({'wartung':1,'heute':-1},('wartung','heute'))
        next_approval = current.approval('B',later)
        with self.assertRaises(ValueError):
            base.add('B',('wartung','heute'),later,next_approval)
        current = current.add('B',('wartung','heute'),later,next_approval)
        data = current.pack()
        with self.assertRaises(ValueError):
            fz.Receiver.restore(before,pin(data))
        current = fz.Receiver.restore(data,pin(data))
        withdrawn = current.remove('A')
        with self.assertRaises(ValueError):
            fz.Receiver.restore(data,pin(withdrawn.pack()))
        self.assertEqual(dict(json.loads(withdrawn.head())[1]),
                         {'betrieb':1,'wartung':-1,'einsatz':5,'heute':-1})
        self.assertEqual(current.remove('B').remove('A').head(),base.head())
        self.assertEqual(withdrawn.remove('B').head(),base.head())
        hints = ['heute wartung','betrieb heute','einsatz heute']
        heads = [x.head() for x in (current,withdrawn)]
        plans,_ = study.restart([([(h.decode(),pin(h))],hints) for h in heads])
        self.assertEqual(plans,[[['geprueft','freigegeben','geprueft']],
                                [['freigegeben','geprueft','geprueft']]])

    def test_one_paid_question_per_case_and_cost_by_stage(self):
        purchases = Counter()
        original = study.ft.purchase
        seed = 12001
        def count(host,anchor,item,action,truth,*args,**kwargs):
            purchases[host.revision] += 1
            return original(host,anchor,item,action,truth,*args,**kwargs)
        with patch.object(study.ft,'purchase',count):
            result = study.run([seed])
        # Each FT question has two contacts. Three receiver worlds and six
        # counterfactual plans each see the same donor and later peer.
        self.assertEqual(sorted(purchases.values()),[8,8,8,8,32,96,96,96])
        self.assertEqual(result['costs'],{'local':16,'peer':16,'donor':64})
        self.assertEqual(len(result['rows']),3)
        for row in result['rows']:
            self.assertEqual([x[-1] for x in row['totals']],[32]*6)
