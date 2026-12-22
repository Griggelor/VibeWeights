"""Continue the actual PT11AB learner. Private additions can themselves be reused."""
import json
from time import perf_counter
import numpy as np
from lineage11ac import protected, require, memory_kib, encode, digest, compare, main
from trial_joint11ab import (course, materials, build, teach, prepare, train, sample,
                             initial, predict, targets, FORMS, VERBS, SHIFT)
from trial_transfer11ab import truth
from vibeweights.learning11ac import lesson, apply, extend

MODES = ('stock', 'detached', 'shifted', 'temporary', 'carry', 'fixed', 'random_examples', 'active')
GROUPS = ('old', 'pair', 'new')
TASKS = (('floor','plain'), ('mirror','plain'), ('reverse','plain'), ('double','plain'),
         ('floor','window'), ('reverse','window'), ('mirror','sensor'), ('double','sensor'),
         ('floor','other'), ('reverse','oblique'), ('mirror','product'), ('floor','nested'))


def answer(x, task):
    world, effect = TASKS[task]
    a, b = x[:, 8], x[:, 9]
    if effect == 'oblique':
        return targets(x, world) ^ (a+.65*b > .1)
    if effect == 'product':
        return targets(x, world) ^ (a*b > .15)
    if effect == 'nested':
        return truth(x, world, 'window') ^ (x[:, 7] > .2)
    return truth(x, world, effect)


def schedule(seed):
    rng = np.random.default_rng([seed, 350])
    familiar = {}
    for w, text, _ in course(seed):
        familiar.setdefault(w, text)
    words = [(place, verb) for place in ('Hafen','Wiese') for verb in VERBS]
    rng.shuffle(words)
    for epoch in range(4):
        for k in rng.permutation(12).tolist():
            text = (familiar[TASKS[k][0]] if k < 4 else
                    FORMS[epoch % 3].format(place=words[k-4][0], verb=words[k-4][1]))
            yield k, text


def packets(seed, base, paths):
    for j, (task, text) in enumerate(schedule(seed)):
        rng = np.random.default_rng([seed, 351, j])
        raw = []
        for key, split, n in [('ask','stream',64), ('confirm','probe',16), ('study','train',160),
                              ('guard','scale',32), ('exam','boundary',32)]:
            raw.extend(sample(f'ac/{seed}/{j}/{key}', split, n))
        x = np.column_stack((raw, rng.normal(size=(304,3))))
        shifted = x[-32:].copy()
        shifted[:, :7] += np.where(np.arange(32)[:, None] % 2, 15, -15)*SHIFT
        shifted[:, 7:] *= 1.8
        x = np.vstack((x, shifted))
        require(len(np.unique(x, axis=0)) == 336, 'input overlap')
        p = predict(initial(base, x), x, paths)[1]
        yield j, (task, text, x, p, answer(x, task))


def evaluate(event, x, old, paths, y):
    p = extend(x, old, paths)
    require(p.shape[1] == event['n'], 'mismatched stock')
    v = event['selected']
    chosen = p[:, event['pick']] if v is None else apply(v, x, p)
    hits = ((chosen >= .5) == y).reshape(2, 32).sum(axis=1)
    return [int(((p[:32, event['pre']] >= .5) == y[:32]).sum()), *hits.tolist()]


def block(seed, data, reader, rules, mode, start=0, stop=48, saved=None, omit=None, invert=False):
    if saved is not None:
        body, seal = saved
        require(digest(body) == seal, 'bad checkpoint')
        key, state, log = json.loads(body)
        require(key == [seed, mode, start] and (omit is None or start <= omit), 'foreign history')
    else:
        require(start == 0, 'missing checkpoint')
        state, log = dict(reader=reader, paths=[], last=-1), []
    for j in range(start, stop):
        if j == omit:
            continue
        task, text, x, p, y = data[j]
        paid = set()
        def reply(ids):
            require(len(set(ids)) == len(ids) and 0 <= min(ids) <= max(ids) < 272 and
                    not paid.intersection(ids), 'repeated question or exam')
            paid.update(ids)
            return y[ids].tolist()
        event = lesson(state, mode, seed, j, text, x[:272], p[:272], rules, reply)
        require(len(paid) == 28+128*event['block'], 'answer accounting')
        history = state['paths'][:-1] if event['added'] else state['paths']
        scores = evaluate(event, x[272:], p[272:], history, 1-y[272:] if invert else y[272:])
        choice = event['selected']
        log.append(dict(j=j, task=task, scores=scores, width=event['n'], offers=event['offers'],
                        pick=event['pick'], pre=event['pre'], added=event['added'],
                        kind=choice['kind'] if choice else 'stock',
                        source=choice.get('source') if choice else None,
                        queries=event['queries'], study=digest(event['train']) if event['block'] else None))
    body = encode([[seed, mode, stop], state, log])
    return body, digest(body)


def summary(saved):
    _, state, log = json.loads(saved[0])
    def totals(rows):
        return [sum(r['scores'][i] for r in rows) for i in range(3)]
    groups = {name:totals([e for e in log if e['task']//4 == k]) for k, name in enumerate(GROUPS)}
    phases = [totals(log[j:j+12]) for j in range(0, len(log), 12)]
    counts = {}
    for e in log:
        if e['added']:
            counts[e['kind']] = counts.get(e['kind'], 0)+1
    return dict(groups=groups, phases=phases, accepted=counts,
                offered=sum(e['offers'] for e in log),
                spent=[e['j'] for e in log if e['study'] is not None], totals=totals(log), blocks=sum(e['study'] is not None for e in log),
                added=len(state['paths']), reader_bytes=len(encode(state['reader']).encode()),
                extension_bytes=len(encode(state['paths']).encode()), seal=saved[1], log=log)


def run(seed, folder):
    start = perf_counter()
    times = {}
    with protected(seed, folder) as (live, _, _, _, proof):
        base = train(seed, prepare(seed, live.open.model), 'binary')[1]
        before = digest(base.state())
        stock = build(seed, dict(materials(seed, base)), True)
        reply, snapshot = teach(seed, stock[0], 'dream')
        paths = json.loads(stock[2][0])[2]
        reader = json.loads(snapshot[0])[1]
        rules = [v for v in paths if v['kind'] in ('patch','feature')]
        seal = digest([paths, reader])
        data = dict(packets(seed, base, paths))
        arms = {}
        for mode in MODES:
            t = perf_counter()
            saved = block(seed, data, reader, rules, mode)
            times[mode] = perf_counter()-t
            arms[mode] = summary(saved)
        def replay(**kw):
            return block(seed, data, reader, rules, 'active', **kw)
        prefix = replay(stop=24)
        require(saved == replay(start=24, saved=prefix), 'restart')
        log = arms['active']['log']
        first = next(e['j'] for e in log if e['study'] is not None)
        without = replay(omit=first)
        rebuilt = replay(start=first, saved=replay(stop=first), omit=first)
        require(without == rebuilt and without != saved, 'withdrawal')
        revised = summary(without)['log']
        changed = sum(e['queries'] != log[e['j']]['queries'] for e in revised if e['j'] > first)
        negative = replay(invert=True)
        _, st, events = json.loads(saved[0])
        _, neg, reversed_events = json.loads(negative[0])
        for e in reversed_events:
            e['scores'] = [32-v for v in e['scores']]
        require(st == neg and events == reversed_events, 'exam affected student')
        require(before == digest(base.state()) and seal == digest([paths, reader]), 'prior changed')
        proof.update(restart=True, withdrawal=True, blind=True, removed=first,
                     changed_questions=changed, revised=without[1])
        for mode, row in arms.items():
            if mode != 'active':
                row['log_digest'] = digest(row.pop('log'))
    return dict(seed=seed, arms=arms, proof=proof, weights=stock[2][1], reader=reply['reader'],
                original=len(paths)+2, templates=len(rules)), dict(seconds=perf_counter()-start,
                peak_kib=memory_kib(), **times)


def contrasts(rows):
    pairs = [('temporary', m) for m in ('stock','detached','shifted')]+[('carry','temporary')]+[
        ('active',m) for m in ('carry','fixed','random_examples')]
    def value(r, mode, group, i):
        a = r['arms'][mode]
        return (a['totals'] if group == 'all' else a['groups'][group])[i]
    return {f'{a}-{b}/{g}/{metric}':compare(rows, lambda r:value(r,a,g,i)-value(r,b,g,i))
            for a,b in pairs for g in ('all',)+GROUPS for i,metric in enumerate(('before','hits','transfer'))}


if __name__ == '__main__':
    main(run, contrasts)

