"""Reconstruct the exported rows, recipient weights and standalone answers from seeds."""
from itertools import combinations
from pathlib import Path
from random import Random
import runpy

gh = runpy.run_path(str(Path(__file__).with_name('verify_gh.py')))
WORDS, wire, digest, label = (gh[k] for k in ('WORDS', 'wire', 'digest', 'label'))
ARMS = ['local', 'first', 'second', 'uniform', 'shuffled', 'fused']
PIN = 'd05620ca48f82040db721d1c643cdc123595843133ee1b139b493d5df63b0c2b'


def signed(seed, world, data, i, scope):
    focus = Random(f'gm-skills-{seed}-{i}').sample(WORDS, 4)
    changed = Random(f'gm-flip-{seed}-{i}').choice(scope) if world == 'shift' else None
    out = {}
    for w in scope:
        truth = gh['target'](seed, w)
        if w == changed:
            truth = [-q for q in truth]
        pool = data[w][198*i:198*(i+1)]
        private = gh['learn'](pool[192:], truth)
        members = []
        for j in range(6):
            if w in (focus[j % 4], focus[(j+1) % 4]):
                direction = truth
            else:
                direction = gh['x'](Random(f'gm-other-{seed}-{i}-{j}-{w}').randrange(512))
            members.append(gh['learn'](pool[j*32:j*32+32], direction))
        out[w] = gh['route'](private, members, range(6))
    return out


def modelsize(contents):
    return len(wire(['gm-linear-1', sorted(contents.items())]))


def applications(weights, cases):
    return [label(weights[w], x) for w, x in cases]


def simulate(seed, world):
    data = {w: Random(f'gm-order-{seed}-{w}').sample(range(512), 432) for w in WORDS}
    truth = {w: gh['target'](seed, w) for w in WORDS}
    order = Random(f'gm-scope-{seed}').sample(WORDS, 4)
    scopes = [sorted(order[:3]), sorted(order[1:])]
    exports = [signed(seed, world, data, i, scope) for i, scope in enumerate(scopes)]
    shuffled = [{w: member[words[j-1]] for j, w in enumerate(words)}
                for member, words in zip(exports, scopes, strict=True)]
    tasks = [(w, gh['x'](v)) for w in WORDS for v in data[w][408:414]]
    pool = {w: iter(data[w][414:]) for w in WORDS}
    for triple in list(combinations(WORDS, 3))*6:
        tasks.extend((w, gh['x'](next(pool[w]))) for w in triple)
    reference = applications(truth, tasks)
    answers, rows = [], []
    for stage in (1, 2):
        local = {w: gh['learn'](data[w][396:396+stage*6], truth[w]) for w in WORDS}

        def combine(received):
            return {w: gh['route'](local[w], [r.get(w) for r in received], range(len(received)))
                    for w in WORDS}

        uniform = {}
        for w in WORDS:
            components = [gh['norm'](v[w]) for v in [local]+exports if w in v]
            uniform[w] = list(map(sum, zip(*components)))
        fused = combine(exports)
        models = [local, combine(exports[:1]), combine(exports[1:]), uniform, combine(shuffled), fused]
        output = [applications(model, tasks) for model in models]
        answers.append(output)
        singles, triples = [], []
        for chosen in output:
            good = [i == j for i, j in zip(chosen, reference)]
            singles.append(format(gh['bits'](good[:24]), '06x'))
            triples.append(format(gh['bits'](all(good[k:k+3]) for k in range(24, 96, 3)), '06x'))
        people = [[s, s, sorted(v.items())] for s, v in zip(('first', 'second'), exports)]
        bundle = ['gh-1', 'x'*32, people, ['local', 'own', sorted(local.items())], [], [], [], 2+stage]
        sizes = [*map(modelsize, exports), len(wire(bundle)), modelsize(fused)]
        rows.append([seed, world, stage, sizes, singles, triples])
    a, b = [v.copy() for v in exports]
    w1, w2 = sorted(set(a) & set(b))
    index = max(range(9), key=lambda k: abs(a[w1][k]))
    a[w1] = [v if i != index else 0 for i, v in enumerate(a[w1])]
    del b[w2]
    removed = [answers[-1][2], answers[-1][1], applications(combine([a, b]), tasks)]
    return rows, answers, removed, [w1, w2, index]


def reconstruct():
    rows, plans, post, keys, summary = [], [], [], [], {}
    for seed in range(22000, 22128):
        for world in ('aligned', 'shift'):
            records, answers, removal, key = simulate(seed, world)
            rows.extend(records)
            plans.extend(answers)
            post.append(removal)
            keys.append(key)
    for world in ('aligned', 'shift'):
        group = [r for r in rows if r[1] == world and r[2] == 2]
        singles = [sum(int(v, 16).bit_count() for v in column) for column in zip(*(r[4] for r in group))]
        triples = [[int(v, 16).bit_count() for v in column] for column in zip(*(r[5] for r in group))]
        diffs = {a: gh['diff']([x-y for x, y in zip(triples[-1], base)])
                 for a, base in zip(ARMS, triples[:-1])}
        success = singles[-1] >= singles[0] and all(min(d, w-l) > 0 for d, w, l, *_ in diffs.values())
        summary[world] = dict(diffs=diffs, singles=singles, triples=list(map(sum, triples)), passed=success)
    return dict(schema='vw-gm-1', arms=ARMS, fields=['seed', 'world', 'stage', 'bytes', 'single', 'triple'],
                cost=dict(each_donor=792, local_step=24), rows=rows, nested=keys, summary=summary,
                replay=digest(wire(plans)), isolated=digest(wire([v[-1:] for v in plans])),
                withdrawal=digest(wire(post)), passed=all(v['passed'] for v in summary.values()))


def verify():
    raw = Path(__file__).with_name('fused11gm.json').read_bytes()
    if raw != wire(reconstruct())+b'\n' or digest(raw) != PIN:
        raise ValueError('inconsistent GM evidence')
    print('GM: 512 learning states, 73728 triples, 768 removals and digests agree')


if __name__ == '__main__':
    verify()
