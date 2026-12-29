"""Independent GP host probes. Compare real charges and information flow."""
import unittest
from unittest.mock import patch

from scripts import probe11gp as hospital
from vibeweights import probe11gp as gp


def start(mode='selected'):
    local = gp.Expert.build('base','home',{'x':(0,0)})
    return gp.Workshop.start('r',local,{'x':0},(('s','x'),),mode)


class Guard(unittest.TestCase):
    def test_hex_text_cannot_authorize_delivery(self):
        state = start('uniform')
        raw = gp.gm.Head.build({'x':(1,2)}).pack()
        move = gp.Move('import','x','s')
        with self.assertRaises(ValueError):
            state.observe(move,raw,state.approval(move,raw.hex()))
        received = state.observe(move,raw,state.approval(move,raw))
        self.assertEqual(received.costs,(0,0,1,0))

    def test_choose_before_seeing_truth_or_prediction(self):
        events = []
        class Observe(dict):
            def __getitem__(self,key):
                events.append(key)
                return super().__getitem__(key)
        select = gp.Workshop.question
        def choose(*args):
            result = select(*args)
            events.append(result)
            return result
        state = start()
        query = state.choose({'x':4},2)
        pool = ((1,0),(0,1))
        self.assertEqual(query,gp.Move('check','x','s'))
        for label,donor,delta in ((-1,-1,1),(1,-1,-1),(-1,1,0)):
            packets = Observe({('s','x'):gp.gm.Head.build({'x':(donor,0)}).pack()})
            events.clear()
            with patch.object(gp.Workshop,'question',choose):
                after,amount,lesson,gain = hospital.opportunity(state,query,pool,Observe(x=(label,0)),packets)
            self.assertEqual(events,[pool[0],'x',('s','x')])
            self.assertEqual((amount,lesson,gain),(0,None,delta))
            self.assertEqual((after.local,after.costs),(state.local,(1,0,0,0)))
            if gain > 0:
                offer = after.choose({'x':4},1)
                self.assertEqual(offer,gp.Move('import','x','s'))
                # Fresh own feedback invalidates the old comparison.
                learned = hospital.apply(after,gp.Move('teach','x'),(pool[0],1))
                self.assertFalse(learned.checks)
                with self.assertRaises(ValueError):
                    hospital.apply(learned,offer,packets['s','x'])
                paid = hospital.apply(after,offer,packets['s','x'])
                cut = paid.withdraw('s','x')
                self.assertEqual(cut.head().pack(),state.head().pack())
                with self.assertRaises(ValueError):
                    hospital.apply(cut,query,1,pool[0])
            else:
                self.assertNotEqual(after.choose({'x':4},1).kind,'import')
