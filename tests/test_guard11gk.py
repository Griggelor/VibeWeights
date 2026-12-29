"""Independent syllabus marginal-value and paid-choice controls."""
from unittest import TestCase
from unittest.mock import patch

from scripts import syllabus11gk as study
from vibeweights import syllabus11gk as gk


class SyllabusGuard(TestCase):
    def test_signed_importance_correction_for_a_single_flip(self):
        # A nonzero negative coefficient on the observed count 2 switches
        # the initial tie to release. Two equiprobable probes yield 5 vs 2.
        model = [0, 0, -100, 0, 0, 0]*2
        history = (('betrieb', 'geprueft', 2),)
        questions = [('betrieb', 'geprueft', 2), ('betrieb', 'freigegeben', 5)]
        policy = gk.fit(model, [(history, probe) for probe in questions])
        self.assertEqual(policy[:4], [3000000]*4)
        self.assertEqual(policy[4:], [0]*12)
        self.assertEqual(gk.fit([0]*12, [(history, probe) for probe in questions]), [0]*16)

    def test_repeated_actions_equal_independent_ft_usage(self):
        seed = 15057
        host = study.gg.hosts()[1]
        gap, known, demand = study.schedule(seed, True)
        plans = [[a]*8 for a in ('geprueft', 'freigegeben', 'geprueft')]
        label = 'masked-skew'
        actual = study.evaluate(host, seed, label, study.WORDS.index(gap), demand, plans)
        school = study.ft.bind(host, ['gk', seed, label])
        previous, slots = {}, []
        for j, word in enumerate(study.order(demand)):
            visit = previous.get(word, 0)
            case = study.gg.scene(seed, word, visit, j, 'masked', True)
            slots.append((word, case))
            previous[word] = visit+1
        for arm, plan in enumerate(plans):
            output = [study.gg.apply(school, study.gg.roles(seed)[c.anchor], c, a, True)
                      for (_, c), a in zip(slots, plan, strict=True)]
            hits, visible = zip(*output)
            self.assertEqual(actual[arm][1:4], [sum(hits), sum(visible),
                             sum(h for (w, _), h in zip(slots, hits) if w == gap)])
        self.assertEqual(actual[0], actual[2])
        self.assertEqual(actual[1][-2:], [actual[1][1], actual[0][1]])

    def test_replanning_receives_only_paid_prefix_and_demand(self):
        example = study.reference()
        host = study.gg.hosts()[1]
        learner = gk.choose
        seen = []

        def observe(policy, head, lessons, demand, arm):
            self.assertEqual(head, example)
            self.assertEqual(sum(demand), 8)
            self.assertIn(len(lessons), range(6, 14))
            self.assertTrue(all(w in study.WORDS and a in study.gg.ACTIONS and 0 <= r <= 5
                                for w, a, r in lessons))
            seen.append((demand, arm, lessons))
            return learner(policy, head, lessons, demand, arm)

        with patch.object(gk, 'choose', observe), patch.object(study.gg, 'probes', side_effect=AssertionError):
            records = list(study.prepare(host, 15057, 'both', [0]*16, example))
        self.assertEqual(len(seen), 2*len(study.ARMS)*8)
        self.assertEqual(len(records), 2)
        for i in range(0, len(seen), 8):
            self.assertEqual(seen[i][2], seen[0][2])
            for j in range(i+1, i+8):
                self.assertEqual(seen[j][2][:-1], seen[j-1][2])
