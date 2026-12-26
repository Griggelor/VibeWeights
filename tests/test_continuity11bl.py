from pathlib import Path
import json
import random
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from studio11ay import Studio, ROOT
from study11bi2 import Fixed, Local, Profile, parameters
from vibeweights.outcomes11bl import OutcomePolicy
from vibeweights.continuity11bl import PARENT, LESSON, checked
from vibeweights.questions11bc import Conversation
from blind11bl import check
from outcomes11bl import pair, probe, reboot


class PolicyTests(unittest.TestCase):
    def test_strict_outcomes_and_receipts(self):
        reader, weights = parameters()
        user = Local('weights', reader, weights)
        user.profiles['x'] = Profile('plain')
        before = user.snapshot()
        for bad in (None, 1, 'failure', ['unknown']):
            self.assertIsNone(user.solve('x', 0, 22, 4, Fixed('false'), lambda *args: bad))
            self.assertEqual(user.snapshot(), before)
        self.assertFalse(check(dict(expect='result', value=0), dict(kind='result', value=False), False))
        self.assertFalse(check(dict(expect='missing',field='tempo'),
                               dict(kind='missing',field='tempo',to='nutzer'), 'Was fehlt?'))

    def test_mixed_protocol_counts_every_question(self):
        from mixed11bl import session, ARMS
        from study11bc import parent, OUT
        from vibeweights.questions11bc import read_policy
        _, lesson, anchor = parent()
        recorded = json.loads((ROOT/'docs/evidence/pt11/continuity11bl/mixed11bl.json').read_bytes())
        got = session('change','fahrt',0,20,anchor,lesson['reader'],read_policy(OUT/'policy.json',anchor))
        self.assertEqual(set(got),set(ARMS))
        self.assertTrue(all(48<=n<=64 for row in got.values() for n in row))
        self.assertEqual(got,recorded['results']['change']['by_family']['fahrt'][0])

    def test_paired_worlds(self):
        for family in ['versand', 'fahrt']:
            for n in (1, 7, 18):
                options, results = probe(family,n,*parameters())
                self.assertEqual(len(options), 2)
                for key in options:
                    self.assertNotEqual(results[0][key],results[1][key])

    def test_real_state_transfer_without_examples(self):
        p = OutcomePolicy()
        for _ in range(32):
            p.observe(['zeit','tempo'], 'zeit', True)
            p.observe(['zeit','tempo'], 'tempo', False)
        q = OutcomePolicy.restore(reboot([p.export()])[0])
        for seed in range(25):
            self.assertEqual(q.choose(['tempo','zeit'],random.Random(seed)),
                             p.choose(['zeit','tempo'],random.Random(seed)))
        self.assertEqual(q.choose(['tempo','zeit'],random.Random(1)),'zeit')
        self.assertEqual(q.choose(['tempo'],random.Random(1)),'tempo')
        for wrong in (True, 1.0, 4):
            with self.assertRaises(ValueError):
                OutcomePolicy.restore({**p.export(), 'version':wrong})
        with self.assertRaises(ValueError):
            q.observe(['zeit','tempo'], 'zeit', 'failure')
        with self.assertRaises(ValueError):
            OutcomePolicy.restore(dict(version=1, decay=1, groups=[[['a'],[[3,2]]]]))


class LocalSession(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name)
        self.app = Studio(ROOT, self.path, questions_only=True)

    def send(self, text, reader='practice', **extra):
        return self.app.handle(dict(op='chat',reader=reader,text=text,**extra))

    def test_training_is_local_and_no_fabricated_answer(self):
        first = self.send('Fahrt zeit 3 s')
        self.assertEqual(first['updates'],0)
        field = first['field']
        other = 'tempo' if field == 'halt' else 'halt'
        facts = dict(tempo='2 m/s', halt='nie')
        with self.assertRaises(ValueError):
            self.send(f'Angabe {other} {facts[other]}')
        more = self.send(f'Angabe {field} {facts[field]}')
        self.assertEqual((more['updates'],more['kind'],more['field']),(1,'missing',other))
        done = self.send(f'Angabe {other} {facts[other]}')
        self.assertEqual((done['updates'],done['value']),(1,6))
        with self.assertRaises(ValueError):
            self.send('Korrektur zeit 3 kg')
        self.assertEqual(self.app.practice.updates,1)
        result = self.send('Korrektur zeit 4 s')
        self.assertEqual((result['updates'], result['value']), (0,8))
        for cmd in ('Merken','Öffnen','Frage: Widerruf'):
            with self.assertRaises(ValueError):
                self.send(cmd)
        self.assertEqual(list(self.path.iterdir()),[])

    def test_counter_changes_actual_next_request_and_is_revocable(self):
        self.send('Fahrt zeit 5 s')
        self.app.practice.rng.seed(123)
        def block(useful):
            hits = []
            for n in range(52):
                field = self.send(f'Fahrt zeit {1+n%20} s')['field']
                answers = dict(tempo='0 m/s' if useful=='tempo' else '2 m/s',
                               halt='0 s' if useful=='halt' else 'nie')
                result = self.send(f'Angabe {field} {answers[field]}')
                self.assertEqual(result['kind']=='result',field==useful)
                hits.append(field==useful)
            self.assertGreater(sum(hits[-32:]),23)
        block('tempo')
        block('halt')
        self.assertEqual(self.app.practice.updates,104)
        self.send('Widerruf')
        self.assertEqual(self.app.practice.policy.counts,{})
        self.assertEqual(self.app.practice.updates,0)

    def test_stale_dialog_and_lost_source(self):
        self.send('Versand Warenwert 5 €, Porto 3 €, Freigrenze 20 €','questions')
        self.send('Merken','questions')
        old = self.app.revision
        self.send('Öffnen','questions')
        with self.assertRaises(ValueError):
            self.send('Widerruf','questions',revision=old)
        self.assertEqual(self.send('Öffnen','questions')['value'],3)
        other = Studio(ROOT, self.path, questions_only=True)
        other.handle(dict(op='chat',reader='questions',text='Widerruf'))
        with self.assertRaises(ValueError):
            self.send('Merken','questions')
        self.assertFalse(list(self.path.iterdir()))

    def test_reader_change_cannot_cancel_training(self):
        field = self.send('Fahrt zeit 3 s')['field']
        unit = 's' if field == 'halt' else 'm/s'
        self.send(f'Angabe {field} 0 {unit}')
        with self.assertRaises(ValueError):
            self.send('Angabe tempo 2 m/s','questions')
        self.assertEqual(self.send('Fahrt zeit 3 s')['updates'],1)
        self.send('Fahrt zeit 3 s','questions')
        self.assertEqual(self.send('Fahrt zeit 3 s')['updates'],1)

    def test_two_pending_questions_stay_separate(self):
        self.assertEqual(self.send('Fahrt zeit 3 s, halt nie','questions')['field'],'tempo')
        self.assertEqual(self.send('Fahrt tempo 4 m/s, halt nie')['field'],'zeit')
        self.assertEqual(self.send('Angabe tempo 2 m/s','questions')['value'],6)
        self.assertEqual(self.send('Angabe zeit 2 s')['value'],8)

    def test_without_media_over_real_cli(self):
        cmd = [sys.executable,'-B',str(ROOT/'scripts/studio11ay.py'),'--practice',
               '--personal',str(self.path)]
        def exchange(messages):
            data = ''.join(json.dumps(t)+'\n' for t in messages)
            proc = subprocess.run(cmd, input=data, text=True, capture_output=True,
                                  cwd=ROOT, timeout=15, check=True)
            return [json.loads(line) for line in proc.stdout.splitlines()]
        q, a, saved, done = exchange(['Fahrt zeit 3 s, halt nie','Angabe tempo 4 m/s',
                                      'Merken','Widerruf'])
        self.assertEqual((q['field'],a['value'],saved['kind'],done['updates']),
                         ('tempo',12,'error',0))
        self.assertEqual(exchange(['Fahrt zeit 3 s'])[0]['updates'],0)
        self.assertFalse(list(self.path.iterdir()))

    def test_bad_checkpoint_is_not_used(self):
        self.send('Fahrt zeit 2 s')
        fake = self.path / 'copy'
        fake.write_bytes(self.app.extension_file.read_bytes()+b' ')
        self.app.extension_file = fake
        with self.assertRaises(ValueError):
            self.send('Fahrt zeit 3 s')
        self.assertIsNone(self.app.dialog)
        self.assertIsNone(self.app.practice)
