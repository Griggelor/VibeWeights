from dataclasses import replace
from unittest import TestCase
from unittest.mock import patch

from scripts import cross11go as lab
from vibeweights import cross11go as go
from vibeweights.specialists11gh import Team

YES = (1,)+(0,)*(go.WIDTH-1)
NEVER = (-1,)+(0,)*(go.WIDTH-1)


def receiver():
    local = go.expert('self','one',(5,2,-3,1))
    other = go.expert('peer','two',(6,2,-3,-5))
    return go.Receiver(lab.WORDS,(3,6,3,2),Team.build('school',(other,),local))


class Transfer(TestCase):
    def test_singleton_cannot_correct_but_shared_features_can(self):
        r = receiver()
        self.assertLess(r.views()[1][3],0)
        self.assertEqual(r.select(YES)[1],(3,))
        self.assertEqual(r.select(NEVER)[1],())
        local = go.expert('self','one',(1,))
        other = go.expert('peer','two',(-5,))
        single = go.Receiver(('a',),(2,),Team.build('school',(other,),local))
        self.assertFalse(list(single.inputs()))
        self.assertEqual(single.select(YES)[0].solve([('a',(1,))]),(0,))

    def test_no_vote_for_identical_copy_from_same_origin(self):
        r = receiver()
        e, = r.team.experts
        dup = replace(r,team=Team.build('school',(e,replace(e,source='copy')),r.team.local))
        self.assertEqual(r.views(),dup.views())
        self.assertEqual(list(r.inputs()),list(dup.inputs()))
        self.assertEqual(r.select(YES),dup.select(YES))

    def test_withdrawal_exact_including_nearly_zero_coordinate(self):
        r = receiver()
        local = go.expert('self','one',(-1,5000000,5000000,5000000))
        empty = replace(r,team=Team.build('school',(),local))
        head,indices = empty.select(YES)
        self.assertFalse(indices)
        self.assertEqual(dict(head.weights)[r.words[0]],(-1,))
        self.assertEqual(r.team.experts[0].source,'peer')

    def test_reject_ambiguous_evidence_or_layout(self):
        r = receiver()
        for attr in [dict(counts=(1,2,True,4)),dict(words=lab.WORDS[:-1]),
                     dict(words=('a','b','b','c')),dict(words=('a','b','c',' '))]:
            with self.assertRaises(ValueError):
                replace(r,**attr)
        with self.assertRaises(ValueError):
            r.select((True,)*go.WIDTH)
        for data in [[],[(YES,1,1)],[(YES,True,False)],[(YES,False,6)],[(YES[:-1],False,1)]]:
            with self.assertRaises(ValueError):
                go.fit(data)

    def test_randomized_feedback_direction_and_indifference(self):
        positive = go.fit([(YES,True,4),(YES,False,1)])
        self.assertGreater(positive[0],0)
        self.assertEqual(go.fit([(YES,True,1),(YES,False,4)]),tuple(-x for x in positive))
        self.assertEqual(go.fit([(YES,True,4),(YES,False,4)]),(0,)*go.WIDTH)

    def test_composed_application_and_isolated_process(self):
        d = lab.run([30000,30001],[30192])
        self.assertEqual(d['samples'],6)
        for seed,world,demand,counts,indices,rows in d['rows']:
            self.assertEqual(sum(counts),14)
            self.assertEqual(sum(demand),8)
            self.assertEqual(len(rows),7)
            self.assertEqual(rows[0][2],sum(demand[j] for j in indices))
            for chosen,total,swaps,new,lost in rows:
                self.assertEqual(total-rows[1][1],new-lost)
                self.assertEqual((chosen^rows[1][0]).bit_count(),swaps)

    def test_altered_inference_fails_before_application(self):
        with patch.object(lab,'isolated',return_value=[]), patch.object(lab,'measured') as score:
            with self.assertRaises(ValueError):
                lab.run([30000,30001],[30192])
            score.assert_not_called()

    def test_no_overlap_or_duplicate_start(self):
        for a,b in [([30000],[30000]),([30000,30000],[30192]),([True],[30192])]:
            with self.assertRaises(ValueError):
                lab.run(a,b)
