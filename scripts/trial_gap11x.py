"""A learner may reject all available channels. Only the host knows the law."""
from collections import Counter
import json
from random import Random
from time import perf_counter
import numpy as np
from lineage11x import compare, digest, encode, main, memory_kib, protected, require
from tasks11s import truth
from trial_method11w import prepare, train, sample
from vibeweights.inquiry11x import choose, questions

WORLDS = ('floor', 'mirror', 'raised', 'reverse', 'double', 'mixed')
MODES = ('challenge', 'distance', 'random')


def answer(x, w, coin):
    if w == 'mixed':
        w = ('floor', 'mirror')[coin]
    if w == 'raised':
        return truth(x[:5]+(x[5]+5, x[6]), 'floor')
    return truth(x, w)


def decide(p, journal):
    seen = [(i, y) for i, y in journal if y is not None]
    ids = [i for i, _ in seen]
    require(len(ids) == len(set(ids)), 'duplicate evidence')
    return choose(p[ids], [y for _, y in seen])


def run(seed, folder):
    t = perf_counter()
    with protected(seed, folder) as (live, spec, past, history, proof):
        net = train(seed, prepare(seed, live.open.model), 'binary')[1]
        baseline = net.state()
        worlds = list(WORLDS)*8
        Random(f'x/{seed}/order').shuffle(worlds)
        scores = {env: {m: {w: Counter() for w in WORLDS} for m in MODES}
                  for env in ('clean', 'fallible')}
        receipts, changed, example = [], 0, None
        for j, w in enumerate(worlds):
            key = f'x/gap/{seed}/{j}'
            x = sample(key+'/pool', 'stream', 128)
            rng = Random(key+'/teacher')
            coins = [rng.randrange(2) for _ in x]
            offers = {m: questions(np.asarray(x), net.predict, [seed, j], m) for m in MODES}
            receipts.append(digest([key, [(m, ids, (p[ids] >= .5).astype(int).tolist())
                                          for m, (ids, p, _) in offers.items()]]))
            exam = sample(key+'/test', 'shift', 64)
            test = np.asarray([answer(v, w, rng.randrange(2)) for v in exam])
            pred = net.predict(exam) >= .5
            active = net.auxiliary(exam)[:, 0] >= 0
            for m, (ids, p, consensus) in offers.items():
                replies = [answer(x[i], w, coins[i])[0] for i in ids]
                for env in scores:
                    journal = list(zip(ids, replies))
                    if env == 'fallible':
                        journal[3] = ids[3], None
                        journal[7] = ids[7], 1-replies[7]
                    selected, abstain = decide(p, journal)
                    # Compare an actual restart and removal of the secondary
                    # reporter's messages with an independently filtered log.
                    first = json.loads(encode(journal[:6]))
                    require(decide(p, first+journal[6:]) == (selected, abstain), 'restart')
                    revised = first[:2]+first[3:]+journal[6:7]+journal[8:]
                    fresh = [(i, y) for k, (i, y) in enumerate(journal) if k not in (2, 7)]
                    require(decide(p, revised) == decide(p, fresh), 'retraction')
                    changed += int(decide(p, revised) != (selected, abstain))
                    bits = (p[ids] >= .5).astype(int)
                    common = (bits == bits[:, :1]).all(axis=1)
                    wrong = bits[:, 0] != replies
                    good = int(((pred[:, selected] == test[:, 0]) & (active == test[:, 1])).sum())
                    scores[env][m][w].update(
                        episodes=1, requests=len(ids), answers=sum(y is not None for _, y in journal),
                        withheld=int(abstain), forced=good, hits=0 if abstain else good,
                        correct_choice=int(w in WORLDS[:2] and WORLDS[selected] == w and not abstain),
                        probes=consensus, shared_wrong=int((common & wrong).sum()))
                    if example is None and m == 'challenge' and env == 'clean' and abstain and (common & wrong).any():
                        i = int(np.flatnonzero(common & wrong)[0])
                        example = dict(case=x[ids[i]], votes=bits[i].tolist(), answer=replies[i],
                                       world=w, registration=receipts[-1])
        require(net.state() == baseline, 'prior changed')
        proof.update(restart=True, withdrawal=True, changed=changed)
    return dict(seed=seed, proof=proof, scores=scores, example=example,
                receipt=digest(receipts)), dict(seconds=perf_counter()-t, peak_kib=memory_kib())


def contrasts(rows):
    def balanced(r, env, mode):
        scores = r['scores'][env][mode]
        return sum(scores[w]['withheld']*(1 if i >= 2 else -2) for i, w in enumerate(WORLDS))
    return {f'{env}/challenge-{m}': compare(rows, lambda r:
            balanced(r, env, 'challenge')-balanced(r, env, m))
            for env in ('clean', 'fallible') for m in MODES[1:]}


if __name__ == '__main__':
    main(run, contrasts)
