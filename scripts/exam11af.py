"""Read-only, paired application panels and separately billed clarification."""
import numpy as np
from teach11af import TARGETS, TURNS, text, draw, tokens, require, paid, extend, phrase
from diagnose11af import cue
from vibeweights.recall11af import hypotheses, pick, consult, Reader
from bridge11af import replay

GROUPS = dict(familiar=range(12), previous=range(16, 20), revised=range(36, 40),
              other=[*range(12, 16), *range(20, 36), *range(40, 43)],
              new=range(44, 60), noise=[43])
METHODS = ('base', 'latest', 'checks', 'full')
STRATEGIES = ('fixed', 'random', 'active')


def panel(t):
    # All meanings share the exact same observations. Even the offered pool cannot
    # identify a hidden task. The teacher alone knows the different outcomes.
    x, old, _ = draw(t, 0, 128, 'af/exam')
    u, past, _ = draw(t, 0, 272, 'af/pool', True)
    labels, replies = {}, {}
    for k in [*range(60), *TARGETS]:
        xx, _, labels[k] = draw(t, k, 128, 'af/exam')
        require(np.array_equal(x, xx), 'unequal exams')
        if k in TARGETS or k == 43:
            ux, _, answers = draw(t, k, 272, 'af/pool', True)
            require(np.array_equal(u, ux), 'unequal questions')
            replies[k] = answers[:64]
    return x, old, labels, u[:64], past[:64], replies


def choices(book, reader, prompt, n):
    key = tokens(prompt)[2]
    base = pick(reader.risk(prompt, n))
    result = dict(base=base, latest=book['newest'].get(key, base))
    for mode in ('checks', 'full'):
        loss = hypotheses(book[mode], reader, prompt, n)
        result[mode] = pick(loss.mean(axis=0))
    return result


def compare(correct, other):
    return [int((correct & ~other).sum()), int((~correct & other).sum())]


def questions(t, costs, pool, answers, right):
    result = {}
    for strategy in STRATEGIES:
        reply, ids = paid(answers)
        i, used, flag = consult(costs, pool, reply, strategy, [t.seed, 905])
        require(used == ids and len(ids) == 4, 'wrong question cost')
        result[strategy] = [i, int(right[:, i].sum()), flag, ids]
    return result


def measure(t, book, turn, panels, anchors):
    x, old, labels, u, past, replies = panels
    state = book['state']
    reader = Reader(state['reader'])
    p = extend(x, old, state['paths'])
    n = p.shape[1]
    hard = p >= .5
    totals = {}
    for g, ids in GROUPS.items():
        current = {m:[] for m in METHODS}
        for k in ids:
            selected = choices(book, reader, text(t, k), n)
            for m, i in selected.items():
                current[m].extend(hard[:, i] == labels[k])
        a, b = np.array(current['base']), np.array(current['full'])
        if turn == -1:
            anchors[g] = a.copy()
        totals[g] = dict(hits={m:int(sum(v)) for m,v in current.items()},
                         against_base=compare(a, b), since_start=compare(anchors[g], b))
    detailed = turn in (96, TURNS[-1])
    if detailed:
        pool = extend(u, past, state['paths'])
    rows = []
    for k in TARGETS:
        prompt = text(t, k)
        key = tokens(prompt)[2]
        selected = choices(book, reader, prompt, n)
        require(choices(book, reader, phrase(prompt, 1), n) == selected, 'word order drift')
        right = hard == labels[k][:, None]
        hits = {m:int(right[:, i].sum()) for m,i in selected.items()}
        r = dict(task=k, hits=hits, selected=selected, added=key in book['newest'],
                 cost=book['full'].get(key, {}).get('seen', 0),
                 against_base=compare(right[:, selected['base']], right[:, selected['full']]))
        for field in ('place', 'verb'):
            masked = cue(prompt, field)
            loss = hypotheses(book['full'], reader, masked, n)
            r[field] = [int(right[:, pick(reader.risk(masked, n))].sum()),
                        int(right[:, pick(loss.mean(axis=0))].sum()), len(loss)]
            if field == 'place' and detailed:
                r['ask'] = questions(t, loss, pool, replies[k], right)
        if detailed:
            r['clear'] = questions(t, hypotheses(book['full'], reader, prompt, n),
                                   pool, replies[k], right)
        rows.append(r)
    result = dict(turn=turn, width=n, groups=totals, tasks=rows)
    if detailed:
        loss = hypotheses(book['full'], reader, text(t, 43), n)
        result['noise'] = questions(t, loss, pool, replies[43], hard == labels[43][:, None])
    if turn == TURNS[-1]:
        # A sensor-only substitution on the same applications with frozen language choices.
        selected = [r['selected']['full'] for r in rows]
        result['bridge'] = replay(t, state, x, selected, np.column_stack([labels[k] for k in TARGETS]))
    return result
