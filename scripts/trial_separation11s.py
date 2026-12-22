"""Fresh control against a related prior rule, with an equal-budget teaching probe."""
from functools import lru_cache
import json
from random import Random
from time import perf_counter

from host11s import bank, batch, clone, hits
from lineage11r import DATA, SEEDS, main, memory_kib, compare, protected, require
from panels11s import assess, classic, teach, tests
from tasks11r import _sample, partition, truth
from trial_recall11s import MODES, common, study


def contrast(seed, split, n=128, targeted=True):
    """Move only the boundary. Use the same input domains in both conditions."""
    require(split in ('train', 'boundary'), 'unexpected split')
    rng = Random(seed)
    result, seen = [], set()
    for _ in range(5000*n):
        x = _sample(rng)
        source, gate, old, sign, size, _, goal = x
        if partition(x) != split:
            continue
        v = old+sign*size
        if targeted:
            if source < gate or v > goal-2 or goal in (3, 25):
                continue
            lo = max(3, (v+goal+1)//2)
            bounds = [rng.randint(lo, goal-1), rng.randint(goal, 25)]
            rng.shuffle(bounds)
        else:
            bounds = rng.sample(range(3, 26), 2)
        pair = [x[:5]+(b, goal) for b in bounds]
        if any(z in seen for z in pair):
            continue
        require(all(partition(z) == split for z in pair), 'pair crossed split')
        seen.update(pair)
        result.append(pair)
        if len(result) == n:
            return result
    raise RuntimeError('missing contrasts')


def answers(pairs):
    return [(x, truth(x, 'floor')) for pair in pairs for x in pair]


def evaluate(net, target, checks, old):
    x, y = target
    good = hits(net, target)
    both = int(good.reshape(-1, 2).all(axis=1).sum())
    return dict(both=both, low=int(good[y[:, 0] == 0].sum()), high=int(good[y[:, 0] == 1].sum()),
                **assess(net, checks, old))


@lru_cache(maxsize=1)
def reference():
    return json.loads((DATA/'recall11s.json').read_text(encoding='utf-8'))['rows']


def run(seed, folder):
    costs, result = {}, {}
    with protected(seed, folder) as (live, spec, past, history, proof):
        models, norm, lessons = bank(seed, live, spec)
        before = [m.state() for m in models]
        transcript, recorded = common(seed, 'floor', models, norm)
        ref = reference()[SEEDS.index(seed)]['worlds']['floor']
        require(recorded == ref['questions'], 'different lesson sequence')
        nets = {}
        for mode in MODES:
            nets[mode], report = study(seed, models, mode, transcript)
            require(report['track'] == ref['arms'][mode]['track'], 'archive drift')
        base = nets['all'].state()
        for mode in ('targeted', 'random'):
            t = perf_counter()
            net = clone(nets['all'], reset=True)
            selected = contrast(f'distinguish/{seed}/train', 'train', targeted=mode == 'targeted')
            for j in range(0, 128, 16):
                teach(net, batch(answers(selected[j:j+16]), norm), lr=.001, pair=0.)
            require(net.step == 8, 'unequal training budget')
            nets[mode] = net
            costs[mode] = perf_counter()-t
        require(nets['all'].state() == base and [m.state() for m in models] == before, 'parent drift')
        exam = contrast(f'distinguish/{seed}/test', 'boundary')
        for pair in exam:
            require({truth(x, 'floor')[0] for x in pair} == {0, 1}
                    and all(truth(x, 'classic') == (0, 1) and truth(x, 'bounce') == (1, 1)
                            for x in pair), 'invalid distinguishing pair')
        target = batch(answers(exam), norm)
        checks = tests(f'matched/{seed}', 'floor', norm, live.pupil.meanings)
        old = classic(f'matched/{seed}', norm)
        for mode, net in nets.items():
            result[mode] = evaluate(net, target, checks, old)
            if mode in MODES:
                require(all(result[mode][k] == ref['arms'][mode][k] for k in (*checks, 'old')),
                        'changed matched outcome')
        costs['peak_kib'] = memory_kib()
    return dict(seed=seed, lessons=lessons, proof=proof, arms=result), costs


def contrasts(rows):
    return {'targeted-random': compare(rows, lambda r: r['arms']['targeted']['both']
                                      -r['arms']['random']['both'])}


if __name__ == '__main__':
    main(run, contrasts)
