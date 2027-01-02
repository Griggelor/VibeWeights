"""Independent checks for delayed judgements and the detached PT12N19 student."""
import itertools
import json
import unittest

from vibeweights import explore12 as e, intent12 as intent


PAIRS = (('2', '3'), ('3', '7'), ('9', '2'), ('11', '12'), ('6', '3'), ('8', '4'))
CHECKS = (('3', '5'), ('4', '7'), ('2', '8'), ('7', '9'))
UNKNOWN = [(x, '') for x in PAIRS]
NEW = [(x, str(2 * int(x[0]) + int(x[1]))) for x in PAIRS]


class IntentTests(unittest.TestCase):
    def test_all_ternary_judgements(self):
        bank = e.seed()
        for bits in itertools.product((True, False, None), repeat=4):
            with self.subTest(bits=bits):
                batch = intent.Batch(bank)
                proposals = batch.begin('q', 'operation', UNKNOWN, CHECKS)
                self.assertEqual([p[2] for p in proposals], ['8', '11', '16', '63'])
                for (token, _, _), bit in zip(proposals, bits, strict=True):
                    batch.reply(token, bit)
                result = batch.finish()
                approved = [bits[:2] == (True, True), bits[2:] == (True, True)]
                status = ['open', 'known', 'ambiguous'][sum(approved)]
                decision = result['decisions']['q']
                self.assertEqual(decision['status'], status)
                self.assertEqual(result['bank'], bank)
                if status == 'known':
                    expected = e.digest(bank[approved.index(True)])
                    self.assertEqual(decision['skill'], expected)
                    self.assertEqual(result['bindings'], [['operation', expected]])
                else:
                    self.assertIsNone(decision['skill'])
                    self.assertEqual(result['bindings'], [])

    def test_interleaving_and_two_names_for_one_new_skill(self):
        def run(order):
            batch = intent.Batch(e.seed())
            calls = [('double', NEW), ('twice', NEW), ('multiply', UNKNOWN)]
            messages = []
            for name, rows in calls[::order]:
                proposals = batch.begin(name, name, rows, CHECKS)
                for token, (a, b), prediction in proposals:
                    target = int(a)*int(b) if name == 'multiply' else 2*int(a)+int(b)
                    messages.append((token, str(target) == prediction))
            self.assertEqual(len(set(t for t, _ in messages)), 12)
            for i in range(4):
                for token, bit in messages[i::4][::order]:
                    batch.reply(token, bit)
            return batch.finish()

        result = run(1)
        self.assertEqual(result, run(-1))
        self.assertEqual(len(result['bank']), len(e.seed()) + 1)
        student = intent.load(intent.export(result))
        for name, status, expected in [('double', 'new', '41'), ('twice', 'new', '41'),
                                        ('multiply', 'known', '195')]:
            decision = result['decisions'][name]
            self.assertEqual(decision['status'], status)
            x = ('13', '15')
            ident = intent.route(student, name.upper() + '!', x)
            self.assertEqual(ident, decision['skill'])
            self.assertEqual(e.infer(student[0][ident], x), expected)
            self.assertIsNone(intent.route(student, name, ('one', 'two')))
        self.assertIsNone(intent.route(student, 'zzz', ('2', '3'), guard=False))

    def test_rejected_messages_do_not_fill_slots_or_reopen_batch(self):
        batch = intent.Batch(e.seed())
        proposals = batch.begin('key', 'add', UNKNOWN, CHECKS)
        foreign = intent.Batch(e.seed()).begin('key', 'multiply', UNKNOWN, CHECKS)
        with self.assertRaises(ValueError):
            batch.begin('key', 'add', UNKNOWN, CHECKS)
        for token, bit in [(foreign[0][0], True), (proposals[0][0], 1),
                           (proposals[0][0], 'yes')]:
            with self.assertRaises(ValueError):
                batch.reply(token, bit)
        first = proposals[0][0]
        batch.reply(first, None)
        with self.assertRaises(ValueError):
            batch.reply(first, True)
        with self.assertRaises(ValueError):
            batch.finish()
        for token, _, _ in proposals[1:]:
            batch.reply(token, False)
        self.assertEqual(batch.finish()['bindings'], [])
        with self.assertRaises(ValueError):
            batch.finish()
        with self.assertRaises(ValueError):
            batch.reply(first, False)
        with self.assertRaises(ValueError):
            batch.begin('next', 'add', UNKNOWN, CHECKS)

    def test_checks_are_distinct_unseen_and_same_type(self):
        batch = intent.Batch(e.seed())
        for bad in (PAIRS[0], CHECKS[1], ('a', 'b')):
            with self.assertRaises(ValueError):
                batch.begin('key', 'add', UNKNOWN, (bad,) + CHECKS[1:])
        self.assertEqual(len(batch.begin('key', 'add', UNKNOWN, CHECKS)), 4)

    def test_fresh_question_separates_equal_hypotheses(self):
        pool = [('2', '2'), ('2', '3')]
        self.assertEqual(intent.question(e.seed(), pool, []), ('2', '3'))
        rows = [(('2', '3'), '5')]
        self.assertEqual(intent.question(e.seed(), pool, rows), ('2', '2'))
        with self.assertRaises(ValueError):
            intent.question(e.seed(), pool, rows + [(('2', '2'), '4')])

    def test_corrupt_text_head_cannot_redirect_after_reload(self):
        bank = e.seed()
        add, mul = map(e.digest, bank[:2])
        raw = intent.export(dict(bank=bank, bindings=[['add', add], ['multiply', mul]]))
        self.assertEqual(intent.route(intent.load(raw), 'add', ('2', '3')), add)
        for field in ('weight', 'version', 'idf', 'unknown'):
            with self.subTest(field=field):
                obj = json.loads(raw)
                head = obj['head']
                if field == 'weight':
                    head['weights'][mul]['w:add'] = 8.0
                elif field == 'version':
                    head['version'] = True
                elif field == 'idf':
                    head['idf']['w:add'] = -1.0
                else:
                    head['weights']['f' * 64] = head['weights'].pop(add)
                with self.assertRaises(ValueError):
                    intent.load(e.encode(obj))
                del obj['checksum']
                obj['checksum'] = e.digest(obj)
                with self.assertRaises(ValueError):
                    intent.load(e.encode(obj))

    def test_exact_repeat_cannot_accept_stale_reply(self):
        stale = intent.Batch(e.seed()).begin('key','add',UNKNOWN,CHECKS)
        batch = intent.Batch(e.seed())
        batch.begin('key','add',UNKNOWN,CHECKS)
        with self.assertRaises(ValueError):
            batch.reply(stale[0][0],True)
