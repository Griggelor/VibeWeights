"""Language, adaptive questions and a growing private repertoire in one course."""
import json
from time import perf_counter
from random import Random
import numpy as np
from lineage11ab import main, protected, digest, encode, compare, require, memory_kib
from trial_method11w import prepare, train, sample
from trial_collision11y import labels, SHIFT
from vibeweights.composition11aa import initial
from vibeweights.development11ab import predict, apply, candidates, dependencies, size
from vibeweights.lesson11ab import Reader, ask

MIDDLE = ('reverse', 'anchor', 'raised', 'double', 'match', 'agree', 'window', 'sensor', 'chain', 'local')
WORLDS = ('floor', 'mirror') + MIDDLE
SLOTS = set(range(8, 18)) | set(range(30, 136, 16))
MODES = ('dream', 'random', 'repeat', 'silent', 'swapped', 'awake')
FORMS = ('{place}. Bitte {verb}.', 'Bitte {verb}. Ort: {place}.', 'Für {place} gilt: {verb}.')
PLACES = ('Garten', 'Atelier', 'Keller', 'Büro')
VERBS = ('halte', 'wende', 'spiegele', 'drehe', 'sichere', 'begrenze')


def course(seed):
    rng = Random(f'ab/course/{seed}')
    middle = [w for w, count in zip(MIDDLE, (18, 16, 14, 8, 13, 11, 10, 10, 10, 8)) for _ in range(count)]
    rng.shuffle(middle)
    order = ['floor', 'mirror']*4 + list(MIDDLE) + middle + ['mirror', 'floor']*4
    phrases = [(c, v) for c in PLACES for v in VERBS]
    rng.shuffle(phrases)
    tally = dict.fromkeys(WORLDS, 0)
    for j, world in enumerate(order):
        # Two descriptions per effect. Familiar words can change meaning across places.
        key = WORLDS.index(world) + len(WORLDS)*(tally[world] % 2)
        tally[world] += 1
        def name(i):
            c, v = phrases[i]
            return FORMS[2 if j >= 136 else j % 2].format(place=c, verb=v)
        yield world, name(key), name((key+1) % len(phrases))


def targets(x, world):
    def answer(k):
        return labels(x[:, :7].astype(int), k)[:, 0]
    c, a, b = x[:, 7:].T
    if world == 'match':
        return (answer('reverse') == (a > b)).astype(int)
    if world == 'agree':
        return (answer('reverse') == answer('anchor')).astype(int)
    if world in ('window', 'chain'):
        window = (answer('mirror') == (abs(a) < .7)).astype(int)
        return window if world == 'window' else window ^ (c > .2)
    if world == 'sensor':
        return (answer('reverse') == ((c > -.9) & (c < .45))).astype(int)
    if world == 'local':
        return answer('double') ^ ((c > .35) & (c < 1.15))
    return answer(world)


def materials(seed, base):
    rng = np.random.default_rng([seed, 127])
    def rows(key, split, n):
        return np.column_stack((sample(key, split, n), rng.normal(size=(n, 3))))
    familiar = rows(f'ab/{seed}/common', 'stream', 4)
    for j, (world, text, alternate) in enumerate(course(seed)):
        key = f'ab/{seed}/{j}/'
        test = rows(key+'test', 'shift', 32)
        shifted = test.copy()
        shifted[:, :7] += np.where(np.arange(32)[:, None] % 2, 15, -15)*SHIFT
        shifted[:, 7:] *= 1.8
        parts = [familiar, rows(key+'pool', 'stream', 64), rows(key+'follow', 'probe', 24), test, shifted]
        if j in SLOTS:
            parts.extend([rows(key+'study', 'train', 192), rows(key+'guard', 'probe', 64)])
        x = np.vstack(parts)
        require(len(np.unique(x, axis=0)) == len(x), 'overlap')
        yield j, (initial(base, x), x, targets(x, world), text, alternate)


def expand(seed, j, paths, packet, two):
    h, x, y, text, alternate = packet
    s, p = predict(h, x, paths)
    event = None
    if j in SLOTS:
        fit, valid = slice(156, 348), slice(348, 412)
        options = candidates(s[fit], x[fit], p[fit], y[fit], [seed, j], two)
        estimates = np.column_stack([apply(path, s, x, h.shape[1]) for path in options])
        score = ((estimates[valid]-y[valid, None])**2).mean(axis=0)
        old = ((p[valid]-y[valid, None])**2).mean(axis=0)
        k = int(score.round(12).argmin())
        choice = options[k]
        add = bool(score[k]+.005 < old.min())
        event = dict(j=j, kind=choice['kind'], added=add, tried=len(options),
                     inputs=dependencies(choice, h.shape[1]), bytes=size([choice]),
                     bounds=[choice.get(v) for v in ('column', 'low', 'high')])
        if add:
            paths.append(choice)
            p = np.column_stack((p, estimates[:, k]))
        # The host records performance by family after admission.
        hits = {}
        for mode in sorted(set(v['kind'] for v in options)):
            ids = [i for i, v in enumerate(options) if v['kind'] == mode]
            i = ids[int(score[ids].round(12).argmin())]
            hits[mode] = ((estimates[92:156, i] >= .5) == y[92:156]).reshape(2, 32).sum(axis=1).tolist()
        event['hits'] = hits
    return (p[:156], y[:156], text, alternate), event


def build(seed, data, two, *, stop=144, saved=None, omit=None):
    if saved is not None:
        body, seal = saved
        require(digest(body) == seal, 'damaged growth checkpoint')
        origin, start, paths = json.loads(body)
        require(origin == [seed, two] and (omit is None or start <= omit), 'foreign history')
    else:
        paths, start = [], 0
    events, stream = [], {}
    for j in range(start, stop):
        if j == omit:
            continue
        stream[j], event = expand(seed, j, paths, data[j], two)
        if event is not None:
            events.append(event)
    body = encode([[seed, two], stop, paths])
    return stream, events, (body, digest(body)), size(paths)


def teach(seed, stream, mode, *, saved=None):
    require(mode in MODES, 'unknown strategy')
    if saved is None:
        reader, log, jobs, facts = Reader(), [], [], []
    else:
        body, seal = saved
        require(digest(body) == seal, 'corrupt context')
        origin, weights, log, jobs, facts = json.loads(body)
        require(origin == [seed, mode], 'wrong reader')
        reader = Reader(weights)
    for j, (p, y, text, alternate) in stream.items():
        spoken = alternate if mode == 'swapped' else None if mode == 'silent' else text
        prior = reader.risk(spoken, p.shape[1])
        pre = int(prior.round(12).argmin())
        order = (4+np.random.default_rng([seed, j, 71]).permutation(64)[:4]).tolist()
        selected, ids, replies, brier = ask(prior, p[:68], lambda ix: y[ix].tolist(), mode, order)
        # Seal choices before scoring. The language model never sees the exam.
        right = (p[92:156] >= .5) == y[92:156, None]
        good = right.reshape(2, 32, -1).sum(axis=1)
        best = int(good[0].max())
        log.append([j, pre, selected, brier, int(good[0, pre]), int(good[0, selected]),
                    int(good[1, selected]), int(good[0, brier]), best, ids])
        # Learn from later cases and revisit the four confirmed questions.
        reader.learn(text, p[68:92], y[68:92])
        if mode != 'awake':
            reader.learn(text, p[ids], np.asarray(replies))
            jobs.append([j, ids, replies])
        facts.append(int(((p[68:92, selected] >= .5) == y[68:92]).sum()))
    body = encode([[seed, mode], reader.state(), log, jobs, facts])
    summary = dict(events=log, known=sum(facts), reader=digest(reader.state()), practice=digest(jobs),
                   context_bytes=len(encode([reader.state(), jobs])))
    return summary, (body, digest(body))


def recall_known(stream, mode, snapshot):
    reader = Reader(json.loads(snapshot[0])[1])
    # At the end, recover old confirmations by their sentence without the
    # instructor's answers or original route index. Never feed these results back.
    recall = []
    for j, (p, y, text, alternate) in stream.items():
        spoken = alternate if mode == 'swapped' else None if mode == 'silent' else text
        width = max((len(v) for v in reader.rows.values()), default=2)
        choice = int(reader.risk(spoken, width)[:p.shape[1]].round(12).argmin())
        recall.append(int(((p[68:92, choice] >= .5) == y[68:92]).sum()))
    return sum(recall)


def summarize(result):
    e = result['events']
    return dict(pre=sum(x[4] for x in e), hits=sum(x[5] for x in e), transfer=sum(x[6] for x in e),
                brier=sum(x[7] for x in e), best=sum(x[8] for x in e),
                optimal=sum(x[5] == x[8] for x in e), delayed=sum(x[5] for x in e if x[0] in (136,137)),
                **{k:v for k,v in result.items() if k != 'events'})


def verify(seed, data, reference, primary):
    stream, events, seal, _ = reference
    first = next(e['j'] for e in events if e['added'])
    for cut, omit in ((72,None), (first,first)):
        prefix, _, snapshot, _ = build(seed, data, True, stop=cut)
        suffix, _, final, _ = build(seed, data, True, saved=snapshot, omit=omit)
        expected = reference if omit is None else build(seed, data, True, omit=omit)
        require(expected[2] == final, 'growth drift')
        prior = teach(seed, prefix, 'dream')[1]
        new = teach(seed, suffix, 'dream', saved=prior)
        fresh = primary if omit is None else teach(seed, expected[0], 'dream')
        require(new == fresh, 'dependent context or practice drift')
    old = {e[0]: e for e in primary[0]['events']}
    later = [e for e in new[0]['events'] if e[0] > first]
    require(final != seal and all(new[0][k] != primary[0][k] for k in ('reader','practice')),
            'no dependent change')
    # Negative control: reverse every exam bit. All visible decisions must persist.
    flipped = {}
    for j, (p, y, text, alt) in stream.items():
        hidden = y.copy()
        hidden[92:] = 1-hidden[92:]
        flipped[j] = p, hidden, text, alt
    counter = teach(seed, flipped, 'dream')[0]
    require(all(counter[k] == primary[0][k] for k in ('reader','practice','known')) and
            all(e[:4] == old[e[0]][:4] and e[9] == old[e[0]][9] and
                all(e[i]+old[e[0]][i] == 32 for i in range(4,8)) for e in counter['events']),
            'hidden labels affected choice')
    return dict(restart=True, withdrawal=True, blind=True, removed=first,
                changed_questions=sum(e[-1] != old[e[0]][-1] for e in later))


def run(seed, folder):
    start = perf_counter()
    arms, costs = {}, {}
    with protected(seed, folder) as (live, _, _, _, proof):
        base = train(seed, prepare(seed, live.open.model), 'binary')[1]
        before = digest(base.state())
        data = dict(materials(seed, base))
        for name, two in [('open', True), ('single_cut', False)]:
            t = perf_counter()
            stock = build(seed, data, two)
            costs[name] = perf_counter()-t
            stream, events, saved, size_bytes = stock
            strategies = {}
            for mode in MODES if two else ('dream',):
                result = teach(seed, stream, mode)
                strategies[mode] = summarize(result[0])
                strategies[mode]['recalled'] = recall_known(stream, mode, result[1])
                if mode == 'dream':
                    strategies[mode]['events'] = result[0]['events']
                    if two:
                        proof.update(verify(seed, data, stock, result))
            arms[name] = dict(search=events, weights=saved[1], weight_bytes=size_bytes, strategies=strategies)
        require(before == digest(base.state()), 'prior changed')
    return dict(seed=seed, schedule=[k[0] for k in course(seed)], arms=arms, proof=proof), dict(
        seconds=perf_counter()-start, peak_kib=memory_kib(), **costs)


def contrasts(rows):
    def value(r, arm, m, key):
        return r['arms'][arm]['strategies'][m][key]
    out = {f'{arm}/{mode}/{k}': compare(rows, lambda r:
           value(r, 'open','dream', k)-value(r, arm, mode, k))
           for arm, mode in [('open',m) for m in MODES[1:]]+[('single_cut','dream')]
           for k in ('hits','transfer','pre','delayed')}
    out['same_questions'] = compare(rows, lambda r: value(r,'open','dream','hits')-value(r,'open','dream','brier'))
    return out


if __name__ == '__main__':
    main(run, contrasts)
