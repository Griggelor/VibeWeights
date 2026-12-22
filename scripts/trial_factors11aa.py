"""Can a shared word representation transfer to unobserved contexts?"""
import json
from time import perf_counter
import numpy as np
from lineage11aa import main, protected, digest, encode, compare, require, memory_kib
from trial_language11aa import (prepare, train, labels, sample, WORLDS, CONTEXTS,
                               VERBS, TRAIN_FORMS, TEST_FORM, read_sentence)
from vibeweights.factors11aa import start, fit, choose

KINDS = ('table', 'shared', 'wide', 'bias')


def tokenize(text, vocabulary):
    context, words = read_sentence(text)
    require(len(words) == 1, 'expected a single verb')
    return tuple(index[token] for index, token in zip(vocabulary, (context, words[0])))


def experiment(base, seed, law):
    pairs = [(c, v) for c in range(4) for v in range(4) if c != v]
    vocabulary = ({}, {})
    records = []
    for i in range(64):
        c, v = pairs[i % len(pairs)]
        text = TRAIN_FORMS[i % 2].format(context=CONTEXTS[c], verb=VERBS[v])
        context, words = read_sentence(text)
        for index, key in zip(vocabulary, (context, words[0])):
            index.setdefault(key, len(index))
        x = np.asarray(sample(f'aa/sentence/{seed}/learn/{i}', 'train', 16), float)
        p = np.clip(base.predict(x)[:, :2], .02, .98)
        y = labels(x, WORLDS[law[c, v]])[:, 0]
        records.extend([(*tokenize(text, vocabulary), *r) for r in np.where(y[:, None], p, 1-p)])
    def training(rows):
        cols = np.asarray(rows)
        return cols[:, 0].astype(int), cols[:, 1].astype(int), cols[:, 2:]
    models = {}
    for kind in KINDS:
        init = start(kind, *map(len, vocabulary), [seed, 123])
        short = fit(init, *training(records), 24)
        long = fit(json.loads(encode(short)), *training(records), 384)
        require(fit(init, *training(records), 384) == long, 'restart drift')
        if kind == 'shared':
            clean = fit(init, *training(records[16:]), 384)
            first = fit(init, *training(records[16:]), 24)
            require(clean == fit(first, *training(records[16:]), 384) and clean != long, 'withdrawal')
        models[kind] = long
        models[kind+'_early'] = short
    scores = {m: [0]*4 for m in models}
    for c in range(4):
        for v in range(4):
            text = TEST_FORM.format(context=CONTEXTS[c], verb=VERBS[v])
            ids = tokenize(text, vocabulary)
            choices = {k: choose(model, *ids) for k, model in models.items()}
            x = np.asarray(sample(f'aa/factors/{seed}/{c}/{v}', 'boundary', 64), float)
            truth = labels(x, WORLDS[law[c, v]])[:, 0]
            pred = base.predict(x) >= .5
            for name, pick in choices.items():
                scores[name][int(c == v)] += int(pick == law[c, v])
                scores[name][2+int(c == v)] += int((pred[:, pick] == truth).sum())
    return dict(scores=scores, states=digest(models), withdrawn=digest(clean), answers=len(records))


def run(seed, folder):
    t = perf_counter()
    with protected(seed, folder) as (live, _, _, _, proof):
        base = train(seed, prepare(seed, live.open.model), 'binary')[1]
        before = digest(base.state())
        context = np.random.default_rng([seed, 11630]).permutation(4)
        law = (context[:, None] % 2) ^ (np.arange(4)[None, :] % 2)
        random = np.random.default_rng([seed, 131]).integers(0, 2, (4, 4))
        arms = dict(structured=experiment(base, seed, law), random=experiment(base, seed, random))
        require(before == digest(base.state()), 'prior changed')
        proof.update(restart=True, withdrawal=True)
    return dict(seed=seed, arms=arms, proof=proof), dict(seconds=perf_counter()-t, peak_kib=memory_kib())


def contrasts(rows):
    return {f'{w}/shared-{m}/{k}': compare(rows, lambda r:
            r['arms'][w]['scores']['shared'][i]-r['arms'][w]['scores'][m][i])
            for w in ('structured', 'random') for m in ('table', 'wide', 'shared_early', 'bias')
            for i, k in [(1, 'choice'), (3, 'application')]}


if __name__ == '__main__':
    main(run, contrasts)
