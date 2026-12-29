"""Partial transfer, independence, revocation and FT usage."""
import json
import unittest

from scripts import partial11fz as lab
from vibeweights import partial11fz as fz
from vibeweights.assess11fa import encode, pin


class Partial(unittest.TestCase):
    def setUp(self):
        self.base = fz.Receiver(fz.rows({'wartung':5,'betrieb':-1,'morgen':0,'heute':1}))
        self.words = ('betrieb','wartung')
        self.raw = fz.packet({'betrieb':6,'wartung':-7,'morgen':4},self.words)
        self.active = self.base.add('a',self.words,self.raw,self.base.approval('a',self.raw))

    def test_wire_and_only_receiver_features(self):
        self.assertEqual(json.loads(self.raw), ['ft-delta-1',[['betrieb',6],['wartung',-7]]])
        self.assertEqual(fz.request(dict(self.base.local), self.words, 1), ('betrieb',))
        raw = self.active.head()
        self.assertEqual(fz.predict(raw,pin(raw),['wartung heute','morgen betrieb']),
                         ['freigegeben','geprueft'])
        for bad in (b' ', raw+b'\n'):
            with self.assertRaises(ValueError):
                fz.predict(bad,pin(raw),['wartung heute'])

    def test_wrong_receipt_or_replayed_id(self):
        forged = [b'[]',self.raw+b' ',fz.packet({'morgen':-1},('morgen',)),
                  encode(['ft-delta-1',[['betrieb',True],['wartung',1]]]),
                  encode(['ft-delta-1',[['betrieb',7],['betrieb',6],['wartung',-7]]])]
        for raw in forged:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                self.base.add('b',self.words,raw,self.base.approval('b',raw))
        with self.assertRaises(ValueError):
            self.base.add('a',self.words,self.raw,'x'*64)
        for obj in (self.active, self.active.remove('a')):
            with self.assertRaises(ValueError):
                obj.add('a',self.words,self.raw,obj.approval('a',self.raw))

    def test_grant_binds_target_and_source_revision(self):
        grant = self.base.approval('a',self.raw)
        for obj,key in [(self.base,'b'),(self.active.remove('a'),'a'),
                        (fz.Receiver(self.base.local,owner='other'),'a')]:
            with self.assertRaises(ValueError):
                obj.add(key,self.words,self.raw,grant)
        # Identical messages can be attributed to distinct independent revisions.
        second = self.active.add('b',self.words,self.raw,self.active.approval('b',self.raw))
        self.assertEqual(second.remove('a').head(),self.active.head())

    def test_remove_after_other_update_and_restart(self):
        later = fz.packet({'betrieb':-3}, ('betrieb',))
        user = self.active.add('b',('betrieb',),later,self.active.approval('b',later))
        data = user.pack()
        restarted = fz.Receiver.restore(data,pin(data))
        with self.assertRaises(ValueError):
            fz.Receiver.restore(self.active.pack(),pin(data))
        rolled = restarted.remove('a')
        self.assertEqual(dict(json.loads(rolled.head())[1]),
                         {'betrieb':-4,'heute':1,'morgen':0,'wartung':5})
        self.assertEqual(rolled.remove('b').head(),self.base.head())
        with self.assertRaises(ValueError):
            rolled.remove('a')

    def test_held_out_pairs_and_items(self):
        for world in lab.WORLDS:
            seen, items = set(), set()
            for stage in ('local','donor','peer'):
                for _,item,hint,_,_ in lab.scene(12002,stage,world):
                    seen.add(frozenset(hint.split()))
                    items.add(item)
            for _,item,hint,_,_ in lab.scene(12002,'exam',world):
                self.assertNotIn(item,items)
                self.assertNotIn(frozenset(hint.split()),seen)

    def test_real_ft_transfer_and_restart(self):
        result = lab.run([12001])
        self.assertEqual(len(result['rows']),3)
        for row in result['rows']:
            for right,lost,silent,paid in row['totals']:
                self.assertEqual(paid,32)
                self.assertEqual(right+lost+silent,80)
                self.assertGreaterEqual(silent,16)
        self.assertGreater(result['rows'][0]['changed'][-1],0)
        self.assertLess(result['summary']['opposite']['diffs']['local'][0],0)
