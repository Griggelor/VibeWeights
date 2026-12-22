"""Follow-up: remove the supplied head index and ask about informative cases."""
from collections import Counter
import json
from random import Random
from time import perf_counter

import numpy as np
from lineage11w import compare, digest, encode, main, memory_kib, protected, require
from tasks11s import truth
from tasks11u import panels
from trial_method11w import prepare, train, sample, WORLDS
from vibeweights.selection11w import order, select

ARMS = ('distance', 'disagree', 'random')


def exam(net, cases):
    x, y = zip(*(a for pair in cases for a in pair))
    p = net.predict(x)
    gate = net.auxiliary(x)[:, 0] >= 0
    def score(i):
        good = ((p[:, i] >= .5) == np.array(y)[:, 0]) & (gate == np.array(y)[:, 1])
        return int(good.reshape(-1, 2).all(axis=1).sum())
    return [score(i) for i in range(2)]


def replay(votes, first, journal):
    body = encode(journal[:1])
    restored = [tuple(a) for a in json.loads(body)]
    require(select(votes, restored+journal[1:], first) == select(votes, journal, first),
            'restart drift')
    # The query order depends on frozen votes only. Withhold the first source.
    resumed = [(i, y) for i, y in restored+journal[1:] if i != journal[0][0]]
    clean = journal[1:]
    require(resumed == clean and select(votes, resumed, first) == select(votes, clean, first),
            'selection retraction drift')
    return select(votes, resumed, first)[0]


def run(seed, folder):
    start = perf_counter()
    with protected(seed, folder) as (live, spec, past, history, proof):
        data = prepare(seed, live.open.model)
        net = train(seed, data, 'binary')[1]
        control = train(seed, (*data[:3], np.eye(7), data[4]), 'binary')[1]
        baseline = net.state()
        report, receipts = {}, []
        for i, w in enumerate((*WORLDS, 'reverse')):
            arms = {m: Counter() for m in ARMS}
            oracle = Counter()
            for j in range(8):
                key = f'w/choose/{seed}/{w}/{j}'
                # No subject or exam information is sent to order() or select().
                x = sample(key+'/cue', 'stream', 32)
                votes = net.predict(x)
                shuffle = Random(key+'/shuffle').sample(range(32), 32)
                first = Random(key+'/tie').randrange(2)
                offers = {m: order(votes, shuffle, m)[:4] for m in ARMS}
                receipts.append(digest([x, offers, first]))
                answers = {m: [(k, truth(x[k], w)[0]) for k in ids] for m, ids in offers.items()}
                choices = {m: {n: select(votes, log[:n], first) for n in (1, 2, 4)}
                           for m, log in answers.items()}
                tests = panels(key+'/test', w, live.pupil.meanings, n=16)
                hits = exam(net, tests['separate'])
                if w in WORLDS:
                    for part in ('separate', 'positive', 'negative'):
                        oracle[part] += exam(net, tests[part])[i]
                        oracle['raw_'+part] += exam(control, tests[part])[i]
                for mode, counts in arms.items():
                    for n, (channel, loss) in choices[mode].items():
                        counts[f'hits_{n}'] += hits[channel]
                        counts[f'correct_{n}'] += int(w in WORLDS and channel == i)
                    counts['low_loss'] += int(loss < .01)
                    counts['confident_fail'] += int(loss < .01 and hits[channel] < 8)
                    counts['changed'] += int(replay(votes, first, answers[mode]) != channel)
                    counts['paid'] += len(answers[mode])
            report[w] = dict(arms=arms, oracle=oracle)
        require(baseline == net.state(), 'student drift')
        proof.update(restart=True, withdrawal=True)
        costs = dict(seconds=perf_counter()-start, peak_kib=memory_kib())
    return dict(seed=seed, proof=proof, receipt=digest(receipts), worlds=report), costs


def contrasts(rows):
    def score(row, mode):
        return sum(row['worlds'][w]['arms'][mode]['hits_4'] for w in WORLDS)
    return {'distance-'+m: compare(rows, lambda r: score(r, 'distance')-score(r, m))
            for m in ('disagree', 'random')}


if __name__ == '__main__':
    main(run, contrasts)
