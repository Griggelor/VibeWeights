from dataclasses import replace
from hashlib import sha256
import itertools
import json
import unittest

from vibeweights.binding11ew import Contrast, pack, restore
from vibeweights.discovery11eq import Experience
from vibeweights.retention11eq3 import pack as archive
from scripts.discover11eq import CUE, SCOPE, TOPICS, initial, lesson


def pin(raw):
    return sha256(raw).hexdigest()


class BindingTests(unittest.TestCase):
    def setUp(self):
        self.base = initial()
        self.train, self.checks = lesson(TOPICS[0], False, 'counter')
        self.train.append(Experience('fahrt gestrichen', CUE, None, 'alpha'))
        self.checks.append(Experience('wind fahrt gestrichen', CUE, None, 'delta'))
        self.eq = archive(self.base, self.train, self.checks, [(2, 4)])
        self.args = (self.eq, pin(self.eq), self.base.pin)
        self.pairs = [Contrast('ofen fahrt gestrichen zug beendet',
                               'ofen fahrt beendet zug gestrichen', 'assistant', 'beta'),
                      Contrast('ofen fahrt gestrichen kurs geplant',
                               'ofen fahrt geplant kurs gestrichen', 'assistant', 'beta')]
        self.verify = [Contrast('ton zug beendet fahrt gestrichen',
                                'ton zug gestrichen fahrt beendet', 'manager', 'delta'),
                       Contrast('ton kurs geplant fahrt gestrichen',
                                'ton kurs gestrichen fahrt geplant', 'manager', 'delta')]
        self.raw = pack(*self.args, self.pairs, self.verify)
        self.bound = restore(self.raw, pin(self.raw), *self.args)

    def test_operator_cannot_be_taught_as_action(self):
        for op in ('oder', 'keinesfalls', 'eventuell', 'beziehungsweise'):
            train = [Contrast('ofen fahrt gestrichen zug '+op,
                              'ofen fahrt '+op+' zug gestrichen', 'assistant','beta')]
            checks = [Contrast('ton zug '+op+' fahrt gestrichen',
                               'ton zug gestrichen fahrt '+op,'manager','delta')]
            with self.subTest(op=op), self.assertRaises(ValueError):
                pack(*self.args, train, checks)

    def test_exact_permutations_and_revoke(self):
        eq = self.bound.revoke()
        self.assertEqual(eq.rollback().pin, self.base.pin)
        # 120 permutations, only the two clause orders at both anchor edges.
        allowed = {'wind fahrt geplant zug gestrichen', 'wind zug gestrichen fahrt geplant',
                   'fahrt geplant zug gestrichen wind', 'zug gestrichen fahrt geplant wind'}
        for words in itertools.permutations('wind fahrt geplant zug gestrichen'.split()):
            text = ' '.join(words)
            result, path = self.bound.decide(SCOPE, text, CUE)
            self.assertEqual(result.answer, 'assistant' if text in allowed else None)
            self.assertEqual(path, 'separate' if text in allowed else 'withheld')
            self.assertEqual(eq.ask(SCOPE, text, CUE).reason, 'withheld')
        self.assertEqual(self.bound.ask(SCOPE, 'ton kurs gestrichen fahrt beendet', CUE).answer,
                         'manager')

    def test_old_knowledge_conflict_and_ambiguity(self):
        for text in ('wind segel', 'ton rot', 'brennschale frei', 'wind ofen',
                     'unbekannt', 'kein ton', 'probe vertagt', 'ofen fahrt gestrichen',
                     'ofen fahrt geplant zug nie gestrichen', 'ofen zug gestrichen fahrt fahrt',
                     'ofen fahrt beendet zug gestrichen probe vertagt', 'ton fahrt abgesagt'):
            self.assertEqual(self.bound.ask(SCOPE, text, CUE),
                             self.bound.revoke().ask(SCOPE, text, CUE))
        for scope, cue in (('other', CUE), (SCOPE, 'other')):
            with self.assertRaises(ValueError):
                self.bound.ask(scope, self.pairs[0].accepted, cue)

    def test_previous_denial_has_priority_even_for_novel_combination(self):
        self.checks.append(Experience('wind fahrt geplant zug gestrichen', CUE, None, 'delta'))
        raw = archive(self.base, self.train, self.checks, [(2, 4)])
        with self.assertRaisesRegex(ValueError, 'confirmed denial'):
            pack(raw, pin(raw), self.base.pin, self.pairs, self.verify)

    def test_origins_roles_and_evidence(self):
        a, b = self.verify
        for checks in ([], [a], [a, a], [replace(a, origin='beta'), b],
                       [replace(a, term='assistant'), b], [replace(a, origin='foreign'), b],
                       [replace(a, accepted=a.rejected), b],
                       [replace(a, accepted=a.rejected, rejected=a.accepted), b],
                       [replace(a, accepted='ton zug gestrichen fahrt bereit'), b],
                       [replace(a, accepted='ton zug gestrichen fahrt nie',
                                rejected='ton zug nie fahrt gestrichen'), b],
                       [replace(self.pairs[0], origin='delta'), b]):
            with self.subTest(checks=checks), self.assertRaises(ValueError):
                pack(*self.args, self.pairs, checks)
        swapped = pack(*self.args, self.pairs[::-1], self.verify[::-1])
        self.assertEqual(restore(swapped, pin(swapped), *self.args), self.bound)

    def test_pins_and_repinned_corruption(self):
        for raw, digest, args in [(self.raw, '0'*64, self.args),
                                  (self.raw[:-1], pin(self.raw), self.args),
                                  (self.raw, pin(self.raw), (self.eq, pin(self.eq), '0'*64)),
                                  (self.raw, pin(self.raw), (self.eq, '0'*64, self.base.pin))]:
            with self.assertRaises(ValueError):
                restore(raw, digest, *args)
        for mutate in (lambda d: d.update(eq='0'*64), lambda d: d.update(cache=True),
                       lambda d: d['training'].pop(), lambda d: d['checks'][0].pop(),
                       lambda d: d['checks'][1].__setitem__(3, 'beta')):
            data = json.loads(self.raw)
            mutate(data)
            changed = json.dumps(data, sort_keys=True, separators=(',', ':')).encode()
            with self.assertRaises(ValueError):
                restore(changed, pin(changed), *self.args)

    def test_known_development_failures(self):
        from collections import Counter
        from scripts.binding11ew import teach
        from scripts.discover11eq import TERMS
        from scripts.retain11eq3 import panel
        outcomes = Counter()
        for reverse in (False, True):
            for topic in TOPICS:
                (parent, _, eq, extra), _ = teach(topic, reverse)
                bound = restore(extra, pin(extra), eq, pin(eq), parent)
                for key, rows in panel(topic, *(TERMS[::-1] if reverse else TERMS)).items():
                    for text, answer in rows:
                        outcomes[key, bound.ask(SCOPE, text, CUE).answer == answer] += 1
        self.assertEqual(outcomes, {('unrelated', False): 8, ('unrelated', True): 8,
                                    ('unseen', True): 16, ('original', True): 16,
                                    ('alternative', True): 32, ('harmless', True): 32,
                                    ('retained', True): 24})

    def test_study_restart_and_controls(self):
        from scripts.binding11ew import panel, run
        for reverse in (False, True):
            for topic in TOPICS:
                cases = panel(topic, reverse)
                for (p, yes), (q, no) in zip(cases['separate'], cases['linked'], strict=True):
                    self.assertEqual(sorted(p.split()), sorted(q.split()))
                    self.assertIsNotNone(yes)
                    self.assertIsNone(no)
        report = run()
        self.assertEqual((report['branches'], report['questions']), (8, 248))
        arms = report['arms']
        self.assertEqual(arms['abstain']['paths'], {'abstain/abstain/0': 248})
        self.assertEqual(arms['eq3']['scores']['reformulated'], {'wrong': 16})
        self.assertEqual(arms['more']['scores']['separate'], {'lost': 40})
        self.assertEqual(arms['binding']['paths']['separate/alias/1'], 40)
        scores = arms['binding']['scores']
        self.assertEqual(scores['retained'], {'correct': 32})
        self.assertEqual(scores['separate'], {'correct': 40})
        self.assertEqual(scores['unseen'], {'wrong': 16})
        self.assertEqual(scores['unsupported'], {'lost': 24})
        for key in ('negation', 'simple', 'unclear', 'linked', 'reformulated'):
            self.assertEqual(set(scores[key]), {'withheld'})
