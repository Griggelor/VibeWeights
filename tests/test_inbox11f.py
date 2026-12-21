"""PT11F questions-only communication and stale-history controls."""
from copy import deepcopy
import unittest

from vibeweights.inbox11f import VERSION, probe, receive, send
from vibeweights.school10 import digest, encode


class InboxTests(unittest.TestCase):
    def setUp(self):
        self.pool = [(i/32., -.4, 0., 1.) for i in range(32)]
        self.ids = [0, 3, 5, 6, 11, 12, 14, 31]

    def test_roundtrip_is_questions_only(self):
        for sender, recipient in (("a","b"), ("b","a")):
            for ids in (self.ids, list(range(8)), list(range(24,32))):
                body, receipt = send("run",24,sender,self.pool,ids)
                self.assertEqual(body, encode(ids))
                rows = receive("run",24,recipient,self.pool,body,receipt)
                self.assertEqual(rows,[self.pool[i] for i in ids])
                rows.clear()
                self.assertEqual(len(self.pool),32)

    def test_rejects_bad_roles_rounds_and_indices(self):
        for context, n, who in ((" ",1,"a"), ("run",0,"b"), ("run",25,"a"),
                                ("run",True,"b"), ("run",1,"unknown")):
            with self.assertRaises(ValueError):
                send(context,n,who,self.pool,self.ids)
        for indices in (self.ids[:-1], self.ids[::-1], self.ids+[1], tuple(self.ids),
                        [False]+self.ids[1:], [0.]+self.ids[1:], [-1]+self.ids[1:],
                        self.ids[:-1]+[32], self.ids[:-1]+[14]):
            with self.assertRaises(ValueError):
                send("run",1,"a",self.pool,indices)

    def test_host_pool_must_be_complete_and_unlabeled(self):
        body, receipt = send("run",1,"a",self.pool,self.ids)
        for point in (self.pool[0], (0.,0.,0.,True), (0.,0.,0.,0.),
                      (float("nan"),0.,0.,1.), (1.01,0.,0.,1.), (0.,0.,0.,1.,0)):
            pool = self.pool.copy()
            pool[1] = point
            with self.assertRaises(ValueError):
                send("run",1,"a",pool,self.ids)
        # Even a valid change outside the chosen subset invalidates the receipt.
        pool = self.pool.copy()
        pool[1] = (.1,.1,.1,1.)
        with self.assertRaises(ValueError):
            receive("run",1,"b",pool,body,receipt)
        with self.assertRaises(ValueError):
            receive("run",1,"b",pool[:-1],body,receipt)

    def test_matching_receipt_does_not_authorize_metadata(self):
        for raw in ('[0,1,2,3,4,5,6,7,0]', '[0,1,2,3,4,5,6,7] ', '{"label":1}',
                    '[-0,1,2,3,4,5,6,7]', '[false,1,2,3,4,5,6,7]', '!', 'null'):
            stamp = digest([VERSION,"run",1,"a",self.pool,raw])
            with self.assertRaises(ValueError):
                receive("run",1,"b",self.pool,raw,stamp)

    def test_withdrawal_invalidates_future_questions(self):
        old = digest(["basis","run",{"a":[1],"b":[0]}])
        for who in ("a","b"):
            history = {"a":[1],"b":[0]}
            history[who][0] = None
            revised = digest(["basis","run",history])
            body, receipt = send(old,2,"b",self.pool,self.ids)
            with self.assertRaises(ValueError):
                receive(revised,2,"a",self.pool,body,receipt)

    def test_negative_controls_are_independent(self):
        for n in (1,24):
            for ids in (self.ids, list(range(8)), list(range(24,32))):
                message = send("run",n,"a",self.pool,ids)
                packet = ("run",n,"b",self.pool,*message)
                before = deepcopy(packet)
                verdict = probe(*packet)
                self.assertEqual(len(verdict),12)
                self.assertTrue(all(verdict.values()),verdict)
                self.assertEqual(packet,before)
                with self.assertRaises(ValueError):
                    probe(*packet[:-1],"")
