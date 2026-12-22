"""Follow-up for the measured payment schedule. No scores enter the learner."""
import json
from time import perf_counter

import numpy as np
from lineage11x import DATA, SEEDS, compare, digest, encode, main, memory_kib, protected, require
from trial_growth11x import WORLDS, ask, batch, contrasts_panel, curriculum, hits
from trial_gap11x import answer
from trial_method11w import prepare, train, sample
from vibeweights.growth11x import Repertoire

KINDS = ('output', 'private', 'expert')


def course(seed, base, plan, kind, start=None, stop=None, omit=None):
    if start:
        body, receipt = start
        require(digest(body) == receipt, 'corrupted matched control')
        origin, begin, paths, events = json.loads(body)
        require(origin == [seed, kind, plan] and (omit is None or begin <= omit), 'wrong run')
        rep = Repertoire.restore(base, paths)
    else:
        rep, events, begin = Repertoire(base), [], 0
    schedule = curriculum(seed)
    end = len(schedule) if stop is None else stop
    for j in range(begin, end):
        if j == omit:
            continue
        w, key = schedule[j], f'x/grow/{seed}/{j}'
        idx, _, receipt = ask(rep, key+'/request', w, [seed, j], 'distance')
        if plan[j]:
            x, y = batch(key+'/train', w, 'train', 128)
            options = rep.candidates(x, y, idx, [seed, j], only=kind)
            confirm = sample(key+'/selection', 'probe', 64)
            votes = rep.offer(confirm, options)
            registration = digest([receipt, (votes >= .5).astype(int).tolist()])
            labels = np.asarray([answer(v, w, 0)[0] for v in confirm])
            rep.paths.extend(options)
            idx = int(np.argmin(((votes-labels[:, None])**2).mean(axis=0)))
            receipt = digest([registration, labels.tolist()])
        later = batch(key+'/later', w, 'shift', 64)
        events.append([idx, int(hits(rep, idx, later).sum()), receipt])
    if stop is not None:
        body = encode([[seed, kind, plan], end, rep.state(), events])
        return body, digest(body)
    return rep, events


def run(seed, folder):
    costs = {}
    evidence = json.loads((DATA/'growth11x.json').read_text(encoding='utf-8'))['rows'][SEEDS.index(seed)]
    with protected(seed, folder) as (live, spec, past, history, proof):
        require(evidence['seed'] == seed and evidence['proof']['parent'] == proof['parent'],
                'wrong payment plan')
        reference = evidence['arms']['distance']
        plan = [e['paid'] > 12 for e in reference['events']]
        base = train(seed, prepare(seed, live.open.model), 'binary')[1]
        before = base.state()
        reported = {}
        checks = [contrasts_panel(f'x/grow/{seed}/final/{i}', w) for i, w in enumerate(WORLDS)]
        for kind in KINDS:
            args = seed, base, plan, kind
            start = perf_counter()
            rep, events = course(*args)
            costs[kind] = perf_counter()-start
            if kind == 'output':
                checkpoint = course(*args, stop=12)
                resumed, after = course(*args, start=checkpoint)
                require(resumed.state() == rep.state() and after == events, 'control restart')
                omit = plan.index(True) if any(plan) else 0
                first = course(*args, stop=omit)
                corrected, log = course(*args, start=first, omit=omit)
                fresh, clean = course(*args, omit=omit)
                require(log == clean and corrected.state() == fresh.state(), 'control withdrawal')
                proof.update(restart=True, withdrawal=True, removed=omit)
            result = {}
            for i, w in enumerate(WORLDS):
                idx, _, _ = ask(rep, f'x/grow/{seed}/final/{i}/request', w,
                                [seed, 25+i], 'distance')
                result[w] = int(hits(rep, idx, checks[i]).reshape(-1, 2).all(axis=1).sum())
            reported[kind] = dict(choices=[e[0] for e in events], hits=sum(e[1] for e in events),
                                  receipt=digest(events), exam=result, parameters_bytes=rep.bytes(),
                                  extra=len(rep.paths))
        require(before == base.state(), 'prior changed')
        costs['peak_kib'] = memory_kib()
    return dict(seed=seed, proof=proof, paid=sum(plan)*192+12*len(plan), plan=plan,
                reference=sum(e['hits'] for e in reference['events']), arms=reported), costs


def contrasts(rows):
    return {'distance-'+k: compare(rows, lambda r: r['reference']-r['arms'][k]['hits'])
            for k in KINDS}


if __name__ == '__main__':
    main(run, contrasts)
