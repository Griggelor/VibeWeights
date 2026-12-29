"""Independent boundary checks for FU/FV synthetic vector and paid access."""
from unittest import TestCase

from scripts import transfer11fv as fv
from vibeweights.transfer11fv import similarity


class TransferGuardTests(TestCase):
    def setUp(self):
        self.p, self.t, self.v, self.exam = fv.fu.group(113776)
        self.plan = fv.fd.inventory(self.p)

    def test_bad_row_cannot_cancel_a_review(self):
        actor, *_ = fv.prepare(self.p, self.plan, self.v, 'fv')
        self.assertEqual(actor.schedule, ('iwrgfm',))
        word, = actor.schedule
        for bad in (float('nan'), float('inf'), True, .99, 32768, -32769):
            v = dict(self.v)
            v[word] = [bad, *self.v[word][1:]]
            for arm in ('fv','target_part'):
                with self.subTest(bad=bad, arm=arm), self.assertRaises(ValueError):
                    fv.prepare(self.p, self.plan, v, arm)
        for bad in (float('nan'), float('inf')):
            with self.subTest(value=bad), self.assertRaises(ValueError):
                similarity([bad,1],[1,1])

    def test_no_fallback_to_repeat_or_twelve_calls(self):
        with self.assertRaises(ValueError):
            fv.prepare(self.p,self.plan,self.v,'fvv')
        with self.assertRaises(ValueError):
            fv.fu.train(self.p,lambda q:fv.fd.reply(self.t,q),'local',{},'bit')
        with self.assertRaises(ValueError):
            fv.fu.hints(self.p,self.plan,self.v,'allowed')
        with self.assertRaises(ValueError):
            fv.prepare(dict(self.p,paid=self.p['paid'][:-1]),self.plan,self.v,'local')
        actor = fv.fu.session(self.p,'local')
        for limit in (True,3,7.5):
            with self.subTest(limit=limit), self.assertRaises(ValueError):
                fv.fu.continue_session(actor,self.fail,{},'calls',max_calls=limit)
        for dimension in (0,31,33):
            bad = dict(self.v,iwrgfm=[1]*dimension)
            with self.subTest(length=dimension), self.assertRaises(ValueError):
                fv.prepare(self.p,self.plan,bad,'fv')

    def test_only_admitted_words_and_paid_answers_are_required(self):
        # This group has 73 offered words. All contacts here are word
        # questions with 2+7 bits for the request and 3 for the response.
        comparison = fv.teach(self.p,self.t,self.v,{'eleven':11})['results']['eleven']
        anchors = {w for text,_ in self.p['pool']['seed'] for w in text.split()
                   if sum(w in s.split() for s,_ in self.p['pool']['seed']) >= 2}
        allowed = anchors | set(self.plan['local'])
        self.assertLess(allowed, set(self.v))
        for name in ('local','target_part','fv','swap'):
            row = comparison[name]
            restricted = {} if name=='local' else {k:self.v[k] for k in allowed}
            actor,hints,_,read = fv.prepare(self.p,self.plan,restricted,name)
            self.assertEqual(read,row['read'])
            # Delete every unchosen answer and consume each selected one once.
            paid = {w:self.t['words'][w] for w in row['path']}
            self.assertEqual(len(paid),7)
            initial = actor.router
            raw, replay = fv.fu.continue_session(actor,lambda q:paid.pop(q.item),
                                                 hints,'calls',max_calls=11)
            self.assertFalse(paid)
            self.assertEqual(replay['price'],[11,99,33])
            self.assertEqual(replay['model'],row['model'])
            self.assertEqual(replay['path'],row['path'])
            self.assertEqual(initial,fv.fu.session(self.p,'local').router)
            # Derive the permitted learned classes independently of the vectors.
            original = {w:y for w,y,n in initial.weights if n>=2}
            for w in row['path']:
                reply = self.t['words'][w]
                if reply in ('unknown','ambiguous'):
                    original.pop(w,None)
                else:
                    original[w] = reply
            self.assertEqual({w:y for w,y,n in actor.router.weights if n>=2},original)
            model = fv.ek.Council.unpack(raw,row['model'])
            self.assertEqual(model.school.router,actor.router)
