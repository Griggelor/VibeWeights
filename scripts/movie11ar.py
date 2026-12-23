"""Reconstruct four private forecasters. Choose before grading each new recording."""
import json
import numpy as np
from continue11aq import SEEDS, recover, visual_cases, fingerprint, digest, require, Reflect
from resume11aq import DATA, movies, pack, restore
from study11aq import report, fixed_reader, err, fresh, batches, encode
from film11ar import load
from vibeweights.switch11ar import Selector, simple

METHODS = ['last', 'reader', 'short', 'deep', 'sleep']
COSTS = np.zeros(len(METHODS))  # All forecasts are paid for, including discarded ones.


def emit(tag, **data):
    line = 'PT11AR ' + tag + ' ' + encode(data)
    require(len(line) < 7300, 'long record')
    print(line, flush=True)


def select(d, p, y, visible, forecasts):
    model = Selector(COSTS).fit(d, p, y)
    expected = model.estimate(visible, forecasts)
    return expected, model.choose(visible, forecasts), simple(d, p, y, COSTS, visible)


def histogram(choice):
    return np.bincount(choice, minlength=len(METHODS)).tolist()


def adapt(seed, anchor, train, test, old, upper):
    x, y, p, d, ids = train
    # A previous group teaches reliability, another supplies the dream,
    # and the last two training subjects supply genuinely later observations.
    history, practice, later = ids < 15, (ids >= 15) & (ids <= 16), ids > 16
    expected, chosen, _ = select(d[history], p[history], y[history], d[practice], p[practice])
    teacher = p[practice]
    idx = np.arange(len(chosen))
    targets = dict(deep=teacher[:, 3], choice=teacher[idx, chosen],
                   swap=teacher[idx, (chosen+1) % len(METHODS)], real=y[practice], skip=None)
    plan = batches(len(idx), seed+37, 120)
    subsequent = batches(int(later.sum()), seed+41, 60)
    q, t, _, v, _ = test
    a, b = old[:2]

    def score(net):
        out = net.paths(q, 1)[:, 0]
        rare = v[:, 0] >= upper
        return [err(out, t), err(out[rare], t[rare]), err(net.paths(a, 1)[:, 0], b)]

    def update(net, inputs, target, schedule):
        for batch in schedule:
            net.learn(inputs[batch], target[batch], 1, lr=.00045, fast_weight=0.)

    emit('TEACH', seed=seed, counts=histogram(chosen), plan=digest([chosen.tolist(), expected.tolist()]),
         sizes=[int(s.sum()) for s in (history, practice, later)],
         distinct=[len(np.unique(np.concatenate(z))) for z in (plan, subsequent)])
    arms = {}
    for key, target in targets.items():
        clone = fresh(anchor)
        if target is not None:
            update(clone, x[practice], target, plan)
        before = score(clone)
        clone = fresh(Reflect.load(json.loads(encode(clone.save()))))
        update(clone, x[later], y[later], subsequent)
        arms[key] = dict(before=before, after=score(clone), seal=digest(clone.save()))
    emit('DREAM', seed=seed, arms=arms)


def experiment(seed, raw, kth):
    pupil, obj, _, proof = recover(seed)
    old = visual_cases(pupil.net, raw)
    base_x, base_y = old['train'][:2]
    models, controller, _ = report(seed, 'video', Reflect(seed, base_x.shape[1]), old, return_only=True)
    record, = (r for r in json.loads((DATA/'run.json').read_text())
               if r['media'] == 'video' and r['seed'] == seed)
    source = proof['seals'][-1]
    anchor, sleep, control = restore(pack(seed, 'video', source, models, controller), record)
    # Keep the original EPFL normalization, including for unseen KTH subjects.
    origin = raw['train'][0].astype(float)
    mu, sigma = origin.mean(0), np.maximum(.001, origin.std(0))
    def forecasts(a, last):
        z = np.clip((a-mu)/sigma, -5, 5)
        x = np.column_stack([z, pupil.net.forward(0, z)[0]])
        p = np.stack([last.astype(float)*8, fixed_reader(base_x, base_y, x),
                      anchor.paths(x, 1)[:, 0], anchor.paths(x, 4)[:, -1],
                      sleep.paths(x, 1)[:, 0]], axis=1)
        return x, p

    parts = {}
    for split, (a, y, last, manifest, d) in kth.items():
        x, p = forecasts(a, last)
        parts[split] = x, y.astype(float)*8, p, d, np.array([v[0] for v in manifest])
    _, y, p, d, _ = parts['train']
    _, dev_y, dev_p, _, _ = parts['dev']
    _, t, out, v, people = parts['test']
    dev = ((dev_p-dev_y[:, None])**2).mean((0, 2))
    fixed = int(dev.argmin())
    expected, learned, threshold = select(d, p, y, v, out)
    lo, hi = np.quantile(d[:, 0], [.25, .75])
    emit('PLAN', seed=seed, fixed=fixed, dev=dev.tolist(), quartiles=[float(lo), float(hi)],
         choices=histogram(learned), simple=histogram(threshold),
         decision=digest([expected.tolist(), learned.tolist(), threshold.tolist()]),
         forecasts=digest(out.tolist()), state=record['state'], source=source)
    # Log decisions and expected losses before consulting test targets.
    for offset in range(0, len(t), 90):
        zipped = [[int(i), int(j), *np.round(e, 6).tolist()]
                  for i, j, e in zip(learned[offset:offset+90], threshold[offset:offset+90],
                                     expected[offset:offset+90])]
        emit('CHOICE', seed=seed, offset=offset, values=zipped)
    loss = ((out-t[:, None])**2).mean(axis=2)
    ix = np.arange(len(t))
    losses = np.column_stack([loss, loss[:, fixed], loss[ix, threshold], loss[ix, learned]])
    masks = {'all': people > 0, 'quiet': v[:, 0] <= lo, 'active': v[:, 0] >= hi}
    masks.update({str(s): people == s for s in np.unique(people)})
    groups = {k: [int(m.sum()), losses[m].mean(0).tolist(), histogram(learned[m])]
              for k, m in masks.items()}
    emit('GRADE', seed=seed, groups=groups)
    adapt(seed, anchor, parts['train'], parts['test'], old['test'], hi)
    require(fingerprint(pupil) == proof['origin'] and digest(obj.save()) == source, 'changed AP')
    for key, model in [('state', anchor), ('student', sleep), ('controller', control)]:
        require(digest(model.save()) == record[key], 'changed AQ ' + key)
    emit('GUARD', seed=seed, origin=proof['origin'], source=source, state=record['state'],
         student=record['student'], controller=record['controller'])


if __name__ == '__main__':
    raw, kth = movies(), load('kth')
    people, events = set(), set()
    for split, (_, _, _, manifest, _) in kth.items():
        ids, recordings = {r[0] for r in manifest}, {r[2] for r in manifest}
        require(not (people & ids or events & recordings), 'split leak')
        people.update(ids)
        events.update(recordings)
        emit('DATA', split=split, rows=len(manifest), people=sorted(ids), videos=len(recordings),
             manifest=digest(manifest))
    for seed in SEEDS:
        experiment(seed, raw, kth)
