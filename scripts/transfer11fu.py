"""PT11FU. Prospective joint advice and paid reviews on synthetic EK groups."""
from dataclasses import astuple
from itertools import permutations
import json
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory

if __name__ == '__main__' and sys.argv[1:]:
    sys.path[:0] = [str(Path(__file__).resolve().parents[1]/'src'), str(Path(__file__).resolve().parent)]

import numpy as np

from vibeweights.anchor11fo import AnchorInquiry, PREFIX
from vibeweights.inquiry11ek import Question, priorities
from vibeweights.transfer11fu import Ablation, CHOICES, choose
from vibeweights.world11eh import School
if __package__:
    from . import anchor11fo as fo, pivot11fd as fd
else:
    import anchor11fo as fo, pivot11fd as fd

ek, require = fd.ek, fo.require
PAST = range(113728, 113752)
TEST = range(113752, 113776)
ARMS = ('local', 'all', 'target', 'drop', 'part', 'both', 'shuffle', 'swap', 'full', 'full_target')
SWAP = dict(local='local', target='target', part='shuffle', both='swap')


def group(start):
    rng = Random(start)
    labels = ('alpha', 'beta', 'gamma')
    vocabulary = set()

    def word():
        w = ''.join(rng.choices('abcdefghijklmnopqrstuvwxyz', k=rng.randint(6, 9)))
        require(w not in vocabulary, 'synthetic collision')
        vocabulary.add(w)
        return w

    seeds, reserve, scenes, senses, vectors = [], [], {}, {}, {}
    distractors = [word() for _ in range(rng.randint(5, 14))]
    reliability = rng.uniform(.25, .95)
    density = rng.randint(1, 3)
    strong = [word() for _ in labels]
    partial = [word() for _ in labels]
    bad = rng.randrange(3) if start % 2 == 0 else None
    for i, y in enumerate(labels):
        primary, secondary = strong[i], partial[i]
        prototype = [100 * int(j == i) for j in range(32)]
        senses[primary] = y
        vectors[primary] = prototype
        senses[secondary] = 'ambiguous' if i == bad else y
        if i != bad:
            vectors[secondary] = prototype
        seeds.extend((' '.join([primary, secondary, word()]), y) for _ in range(2))
        seeds.append((primary+' '+word(), y))
        terms = [word() for _ in range(7)]
        for term in terms:
            senses[term] = y
            if rng.random() < reliability:
                vectors[term] = prototype
        # One stable and one partial anchor per class. Valid partial anchors
        # can also occur in two disjoint contexts. No flags reach the actor.
        for k in range(12):
            bag = [terms[k % 7], rng.choice(terms), *rng.sample(distractors, density), word()]
            if density == 3:
                bag.extend([word(), word()])
            if k == 0:
                bag.append(primary)
            if k == 1 or (k == 2 and i != bad and rng.random() < .5):
                bag.append(secondary)
            if bad is not None and (bad+1) % 3 == i and k == 3:
                bag.append(partial[bad])
            scenes[' '.join(bag)] = y
        for k in range(12):
            term = primary if k == 11 else rng.choice(terms)
            if bad is not None and (bad+1) % 3 == i and k < 2:
                term += ' '+partial[bad]
            reserve.append((term+' '+word(), y, 'novel'))
        for k in range(3):
            token = secondary if i == bad and k < 2 else word()
            reserve.append((token+' '+word(), None, 'unknown'))
    reserve.extend((a+' '+b+' '+word(), None, 'mixed') for a,b in permutations(strong, 2))
    pool = dict(seed=seeds, offers=sorted(scenes))
    for w in sorted(set(' '.join([*scenes, *(s for s,_ in seeds)]).split())):
        senses.setdefault(w, 'ambiguous' if w in distractors else 'unknown')
        if w not in vectors:
            vectors[w] = [rng.randint(-30, 30) for _ in range(32)]
    teacher = dict(scenes=scenes, words=senses)
    actor = fd.prefix(pool, lambda i,q: fd.reply(teacher,q))
    return (dict(pool=pool, paid=[r.answer for r in actor.log]), teacher, vectors,
            dict(old=seeds, reserve=reserve))


def session(public, arm):
    pool = public['pool']
    actor = Ablation(**pool) if arm == 'drop' else AnchorInquiry(**pool, arm=arm)
    for i in range(PREFIX):
        q = actor.next_question(remaining=ek.LIMITS['bits']-sum(fd.price(actor)))
        actor.answer(q, public['paid'][i])
    return actor


def freeze(public, history):
    if set(public) != {'pool', 'paid'} or set(public['pool']) != {'seed', 'offers'}:
        raise ValueError('unexpected selection input')
    plan = fd.inventory(public)
    actor = session(public, 'target')
    reasons = actor.suspicions()
    features = [plan['failed']/4, len(plan['local'])/len(plan['full']), plan['affected']/36,
                len(reasons)/6, sum(v == 'conflict' for v in reasons.values())/6]
    return dict(public=fd.digest(public), plan=fd.digest(plan), features=features,
                decisions={b:choose(features, history[b]) for b in ek.LIMITS} if history else {})


def vector(vectors, word):
    """Validate only a requested synthetic row, before any numeric conversion."""
    row = vectors[word]
    if (type(row) not in (tuple,list) or len(row) != 32
            or any(type(x) is not int or not -32768 <= x <= 32767 for x in row)):
        raise ValueError('expected 32 signed 16-bit integers')
    return row


def hints(public, plan, vectors, mode):
    if mode not in ('part','full'):
        raise ValueError('unknown read mode')
    if mode == 'part' and not plan['local']:
        return {}, 0
    words = tuple(plan[mode])
    matrix = np.array([vector(vectors,w) for w in words], dtype=np.int16)
    values = priorities(public['pool']['seed'], words, matrix)
    keys = sorted(plan['local'] if mode == 'part' else plan['allowed'])
    return {w:min(fd.CAP, values[w]) for w in keys}, len(words)


def train(public, answer, arm, bonus, budget):
    return continue_session(session(public, arm), answer, bonus, budget)


def continue_session(actor, answer, bonus, budget, *, max_calls=None):
    if budget not in ek.LIMITS:
        raise ValueError('unknown tuition budget')
    if max_calls is not None and (type(max_calls) is not int or max_calls < len(actor.log)):
        raise ValueError('invalid contact limit')
    values = dict.fromkeys(actor.words, 0) | bonus
    require(len(values) == len(actor.words), 'foreign advice')
    while budget == 'bits' or len(actor.log) < ek.LIMITS['calls']:
        if max_calls is not None and len(actor.log) >= max_calls:
            break
        left = ek.LIMITS['bits']-sum(fd.price(actor)) if budget == 'bits' else None
        if left is not None and len(actor.log) > PREFIX and left < sum(actor.cost(Question('word', actor.words[0]))):
            break
        q = actor.next_question(remaining=left, hints=values)
        if q is None:
            break
        require(q.kind == 'word', 'unexpected tariff')
        actor.answer(q, answer(q))
    school = School('inquiry', actor.router, ek.TERMS, ek.CUES, ('local',))
    for j, world in enumerate(actor.router.labels):
        for i, cue in enumerate(ek.CUES):
            school = school.record('inquiry', world, 'local', cue, 1, ek.TERMS[(i+j) % 3])
    raw = ek.Council.from_school(school).pack()
    tail = actor.log[PREFIX:]
    reviews = [r for r in tail if r.question.item in actor._anchors]
    return raw, dict(model=ek.sha256(raw).hexdigest(), price=[len(actor.log), *fd.price(actor)],
                     prefix=[astuple(r) for r in actor.log[:PREFIX]],
                     path=[r.question.item for r in tail],
                     useful=[r.question.item for r in tail if r not in reviews
                             and r.answer in actor.initial.labels],
                     reviews=len(reviews), denied=sum(r.answer=='ambiguous' for r in reviews),
                     ranks=getattr(actor, 'ranks', {}))


def teach(public, teacher, vectors, frozen, history):
    require(freeze(public, history) == frozen, 'changed choice')
    plan = fd.inventory(public)
    prefix = fd.prefix(public['pool'], lambda i,q:fd.reply(teacher,q))
    receipts = [astuple(r) for r in prefix.log]
    models, results = {}, {}
    for budget in ek.LIMITS:
        # Exercise the frozen path first, even though all counterfactual arms
        # are then run too. Check the paid history, actual model and hint read.
        selected = frozen['decisions'].get(budget, {}).get('action')
        if selected:
            advice, size = (hints(public, plan, vectors, 'part')
                            if selected in ('part','both') else ({},0))
            review = 'target' if selected in ('target','both') else 'local'
            snapshot, trace = train(public, lambda q:fd.reply(teacher,q), review, advice, budget)
            require(trace.pop('prefix') == receipts, 'changed selected prefix')
            trace.update(read=size, hint=fd.digest(advice))
        rows = {}
        for name in ARMS:
            if name == 'part':
                part, n = hints(public, plan, vectors, 'part')
                order = list(part)
                Random(11051).shuffle(order)
                shuffle = {w:part[key] for w,key in zip(part, order, strict=True)}
            if name == 'full':
                full, m = hints(public, plan, vectors, 'full')
            bonus, count = {}, 0
            if name in ('part', 'both'):
                bonus, count = part, n
            elif name in ('shuffle', 'swap'):
                bonus, count = shuffle, n
            elif name in ('full', 'full_target'):
                bonus, count = full, m
            arm = ('target' if name in ('target', 'both', 'swap', 'full_target') else
                   name if name in ('all', 'drop') else 'local')
            raw, row = train(public, lambda q:fd.reply(teacher,q), arm, bonus, budget)
            require(row.pop('prefix') == receipts, 'changed prefix')
            calls, sent, received = row['price']
            require((sent+received if budget == 'bits' else calls) <= ek.LIMITS[budget],
                    'overspent')
            require(not rows or row['price'] == rows['local']['price'], 'unequal tuition')
            models[row['model']] = raw.decode()
            rows[name] = dict(row, read=count, hint=fd.digest(bonus))
            if name == selected:
                require(snapshot == raw and trace == rows[name], 'selected path mismatch')
        results[budget] = rows
    return dict(models=models, results=results)


FIELDS = ('right', 'wrong', 'false', 'old_missed', 'missing', 'cost', 'gained', 'lost',
          'reviews', 'denied', 'displaced', 'productive', 'read', 'changed')


def summarize(exam, frozen, training, outputs):
    groups = {}
    for b, rows in training['results'].items():
        baseline = rows['local']
        reference = fo.solved(exam, outputs[baseline['model']]['predictions'])
        metrics = {}
        for a,row in rows.items():
            output = outputs[row['model']]
            solved = fo.solved(exam, output['predictions'])
            # Compare regular requests after the common prefix. Keep changes
            # from the matching control separate from losses relative to local.
            control = rows[{'drop':'target','both':'part','swap':'shuffle',
                            'full_target':'full'}.get(a,'local')]
            displaced = set(control['path'])-set(row['path'])
            values = dict(output['score'], gained=len(solved-reference), lost=len(reference-solved),
                          reviews=row['reviews'], denied=row['denied'], displaced=len(displaced),
                          productive=len(displaced.intersection(control['useful'])), read=row['read'],
                          changed=sum(x!=y for x,y in zip(control['path'],row['path'],strict=True)))
            metrics[a] = [values[k] for k in FIELDS]
        choice = frozen['decisions'].get(b)
        groups[b] = dict(price=baseline['price'], metrics=metrics, decision=choice,
                         ranks=rows['drop']['ranks'],
                         distinct=rows['part']['hint'] != rows['shuffle']['hint'],
                         audit=fd.digest([rows, outputs]))
    return dict(features=frozen['features'], inputs=fd.digest([frozen,exam]), budgets=groups)


def worker(task, payload):
    cmd = [sys.executable, '-I', '-B', '-W', 'error', str(Path(__file__).resolve()), task]
    with TemporaryDirectory() as folder:
        raw = subprocess.check_output(cmd, input=ek.packed(payload), cwd=folder, timeout=120)
    return json.loads(raw)


def cohort(starts, history):
    materials = [group(start) for start in starts]
    public, teacher, vectors, exams = zip(*materials, strict=True)
    frozen = worker('freeze', [[p,history] for p in public])
    trainings = worker('teach', [[p,t,v,f,history]
                      for p,t,v,f in zip(public,teacher,vectors,frozen,strict=True)])
    del materials, public, teacher, vectors
    judged = fo.worker('assess', {str(i):[e,t['models']] for i,(e,t) in
                                  enumerate(zip(exams,trainings,strict=True))})
    return [dict(summarize(e,f,t,judged[str(i)]), start=start)
            for i,(start,e,f,t) in enumerate(zip(starts,exams,frozen,trainings,strict=True))]


def totals(groups, budget):
    arms = {a:dict.fromkeys(FIELDS,0) for a in (*ARMS, 'chosen', 'swapped_choice')}
    for group in groups:
        row = group['budgets'][budget]
        action = row['decision']['action']
        for name, result in arms.items():
            source = {'chosen':action, 'swapped_choice':SWAP[action]}.get(name,name)
            for k, v in zip(FIELDS, row['metrics'][source], strict=True):
                result[k] += v
    t, l, c, f = (arms[k] for k in ('target','local','chosen','full_target'))
    anchor = (not t['old_missed'] and t['cost'] < min(l['cost'], arms['all']['cost'])
              and t['right'] >= l['right'])
    joint = (not (c['old_missed'] or c['wrong'] or c['false'])
             and any(g['budgets'][budget]['decision']['action'] == 'both'
                     and g['budgets'][budget]['metrics']['both'][FIELDS.index('reviews')]
                     and g['budgets'][budget]['metrics']['both'][FIELDS.index('read')]
                     for g in groups)
             and c['read']*2 <= f['read'] and c['cost'] <= f['cost']
             and all(c['right'] > arms[a]['right'] and c['cost'] < arms[a]['cost']
                     for a in (*CHOICES, 'swapped_choice')))
    return dict(arms=arms, anchor=anchor, joint=joint)


def report():
    past = cohort(PAST,{})
    history = {b:[[g['features'],[g['budgets'][b]['metrics'][a][FIELDS.index('cost')]
                                  for a in CHOICES]] for g in past] for b in ek.LIMITS}
    fresh = cohort(TEST,history)
    comparisons = {b:totals(fresh,b) for b in ek.LIMITS}
    return dict(schema='vw-fu-1', history=history, history_digest=fd.digest(past),
                test=fresh, fields=FIELDS, choices=CHOICES, totals=comparisons,
                eligible=all(t['anchor'] and t['joint'] for t in comparisons.values()),
                native_read=False, published=0)


if __name__ == '__main__':
    if len(sys.argv) == 1:
        data = report()
    else:
        task = dict(freeze=freeze, teach=teach)[sys.argv[1]]
        data = [task(*row) for row in json.load(sys.stdin)]
    sys.stdout.buffer.write(ek.packed(data)+b'\n')
