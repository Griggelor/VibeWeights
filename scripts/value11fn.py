"""PT11FN. Separate processes for selection, adaptive teaching and blind restart."""
from itertools import permutations
import json
from pathlib import Path
from random import Random
import subprocess
import sys

import numpy as np

from vibeweights.inquiry11ek import priorities
from vibeweights.value11fn import choose, qualifies
if __package__:
    from . import paths11fj as fj
else:
    import paths11fj as fj

fd, ek = fj.fd, fj.ek
FIXED = ('none','subset','permuted')
HISTORY = range(113680,113704)
TEST = range(113704,113728)


def group(start):
    """Latent concepts generate both the vocabulary and a noisy numerical view."""
    rng = Random(start)
    labels = ('alpha','beta','gamma')
    vocabulary = set()

    def word():
        while True:
            w = ''.join(rng.choices('abcdefghijklmnopqrstuvwxyz', k=rng.randint(6,9)))
            if w not in vocabulary:
                vocabulary.add(w)
                return w

    seeds, reserve, scenes, senses, vectors = [], [], {}, {}, {}
    distractors = [word() for _ in range(rng.randint(4,15))]
    reliability = rng.uniform(.25, .95)
    density = rng.randint(1,3)
    for i,y in enumerate(labels):
        anchor = word()
        vectors[anchor] = [100 * int(j == i) for j in range(32)]
        seeds.extend((anchor+' '+word(), y) for _ in range(3))
        terms = [word() for _ in range(7)]
        for term in terms:
            senses[term] = y
            if rng.random() < reliability:
                vectors[term] = [100 * int(j == i) for j in range(32)]
        for k in range(12):
            text = ' '.join([terms[k%7], rng.choice(terms), *rng.sample(distractors,density), word()])
            scenes[text] = y
        for k in range(12):
            reserve.append((rng.choice(terms)+' '+word(), y, 'novel'))
        reserve.extend((word()+' '+word(), None, 'unknown') for _ in range(3))
    for a,b in permutations(seeds[::3],2):
        reserve.append((a[0]+' '+b[0], None, 'mixed'))
    words = sorted(set(' '.join(scenes).split()))
    for w in words:
        senses.setdefault(w,'ambiguous' if w in distractors else 'unknown')
        if w not in vectors:
            vectors[w] = [rng.randint(-30,30) for _ in range(32)]
    pool = dict(seed=seeds, offers=sorted(scenes))
    teacher = dict(scenes=scenes, words=senses)
    actor = fd.prefix(pool, lambda i,q: fd.reply(teacher,q))
    return (dict(pool=pool, paid=[r.answer for r in actor.log]), teacher, vectors,
            dict(old=seeds, reserve=reserve))


def freeze(public, history):
    if set(public) != {'pool','paid'}:
        raise ValueError('unexpected selection input')
    plan = fd.inventory(public)
    budgets = {}
    for budget in ek.LIMITS:
        baseline = fj.continuation(public,'none',{},budget)
        hint = fj.continuation(public,'local',plan['local'],budget)
        features = [plan['failed']/4, len(plan['local'])/len(plan['full']),
                    plan['affected']/36, abs(hint['estimate']-baseline['estimate'])/36]
        budgets[budget] = dict(features=features, forecast=baseline,
                               decision=choose(features,history[budget]) if history else None)
    return dict(public=fd.digest(public), plan=fd.digest(plan), budgets=budgets,
                candidates=len(plan['local']), available=len(plan['full']))


def read(public, plan, vectors, action):
    if action == 'none' or not plan['local']:
        return {}, 0
    keys = sorted(plan['local'])
    words = tuple(plan['part'])
    matrix = np.array([vectors[w] for w in words], dtype=np.int16)
    scores = priorities(public['pool']['seed'],words,matrix)
    order = keys.copy()
    if action == 'permuted':
        Random(11051).shuffle(order)
    return {k:min(fd.CAP,scores[w]) for k,w in zip(keys,order,strict=True)}, matrix.nbytes


def teach(public, teacher, vectors, frozen, history):
    if freeze(public,history) != frozen:
        raise ValueError('changed decision')
    plan = fd.inventory(public)
    fd.prefix(public['pool'],lambda i,q: fd.verify_answer(public['paid'][i],fd.reply(teacher,q)))
    models, results = {}, {}
    for budget, before in frozen['budgets'].items():
        actions = {a:a for a in FIXED}
        if before['decision']:
            actions['chosen'] = before['decision']['action']
        rows = {}
        for name,action in actions.items():
            hints, size = read(public,plan,vectors,action)
            raw, row = fj.continuation(public,action,hints,budget,lambda q:fd.reply(teacher,q))
            models[row['model']] = raw.hex()
            ids = {fd.digest(w):i for i,w in enumerate(plan['full'])}
            rows[name] = dict(row, vector_bytes=size, hints=[hints[w] for w in sorted(hints)],
                              requests=[ids[x] for x in row['path']])
        fj.tuition(rows,dict.fromkeys(actions,before['forecast']),budget,tuple(actions))
        if 'chosen' in rows and rows['chosen'] != rows[actions['chosen']]:
            raise ArithmeticError('chosen path mismatch')
        results[budget] = rows
    return dict(models=models, results=results)


def assess(exam, models, results):
    for arms in results.values():
        reference = None
        for key in (*FIXED,'chosen'):
            if key not in arms and key == 'chosen':
                continue
            row = arms[key]
            pin = row['model']
            recipient = ek.Council.unpack(bytes.fromhex(models[pin]),pin)
            score = ek.assessment(recipient,exam)
            solved = fj.outcomes(recipient,exam)
            if len(solved) != score['right']:
                raise ArithmeticError('inconsistent answers')
            if reference is None:
                reference = solved
            row.update({k:v for k,v in score.items() if k != 'groups'},
                       gained=sorted(solved-reference), lost=sorted(reference-solved),
                       solved=sorted(solved), path=fd.digest(row['path']))
    return results


def worker(stage, data):
    raw = subprocess.check_output([sys.executable,'-B','-W','error',str(Path(__file__)),stage],
                                  input=ek.packed(data),timeout=120)
    return json.loads(raw)


def cohort(starts, history):
    materials = [group(start) for start in starts]
    public, teacher, vectors, exams = zip(*materials,strict=True)
    frozen = worker('freeze',[[p,history] for p in public])
    trainings = worker('teach',[[p,t,v,f,history]
                      for p,t,v,f in zip(public,teacher,vectors,frozen,strict=True)])
    del materials, public, teacher, vectors
    judged = worker('assess',[[e,t['models'],t['results']]
                    for e,t in zip(exams,trainings,strict=True)])
    for start, exam, info, result in zip(starts,exams,frozen,judged,strict=True):
        info.update(start=start,exam=fd.digest(exam))
        for budget,row in info['budgets'].items():
            row.update(result[budget])
    return frozen


def report():
    past = cohort(HISTORY,{})
    history = {b:[[row['features'],row['subset']['right']-row['none']['right']]
                  for p in past for row in [p['budgets'][b]]] for b in ek.LIMITS}
    fresh = cohort(TEST,history)
    passes = {b:qualifies([p['budgets'][b] for p in fresh]) for b in ek.LIMITS}
    return dict(schema='vw-fn-1', history=past, test=fresh, passes=passes,
                eligible=all(passes.values()), native_read=False, published=0)


if __name__ == '__main__':
    if len(sys.argv) == 1:
        data = report()
    else:
        task = dict(freeze=freeze,teach=teach,assess=assess)[sys.argv[1]]
        data = [task(*row) for row in json.load(sys.stdin)]
    sys.stdout.buffer.write(ek.packed(data)+b'\n')
