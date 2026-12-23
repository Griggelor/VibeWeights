"""Matched controls for the shared decoder. Held-out chains enter scoring only."""
import json
from time import perf_counter
import numpy as np
from life11as import DEST, digest, encode, require, labels, probabilities, softmax
from vibeweights.dream11as import Pool
from vibeweights.repair11at import practice, filter_change

ARMS = ('raw', 'slow', 'cycle', 'anchor', 'private', 'ccf025', 'ccf1', 'ccf4', 'scale', 'shuffle', 'pause', 'swap', 'combined')


def branch(seed, checkpoint, source, start, mode):
    p = Pool.load(json.loads(encode(checkpoint)))
    p.expand(len(source)-start)
    before = p.decoder.copy()
    training = mode if mode in ('cycle', 'anchor', 'slow', 'pause', 'swap') else 'raw'
    count = practice(p, source, start, 45, 'anchor' if mode == 'combined' else training)
    delta = p.decoder-before
    old, new = p.latent[:start], p.latent[start:]
    info = dict(labels=count, raw=digest(p.save()))
    if mode in ('ccf025', 'ccf1', 'ccf4', 'scale', 'shuffle', 'combined'):
        if mode == 'shuffle':
            idx = np.random.default_rng([seed, start, 99]).permutation(len(source))
            old, new = p.latent[idx[:start]], p.latent[idx[start:]]
        mu = {'ccf025': .25, 'ccf4': 4.}.get(mode, 1.)
        adjusted = filter_change(delta, new, old, mu)
        ratio = np.linalg.norm(adjusted)/np.linalg.norm(delta)
        info['ratio'] = round(float(ratio), 8)
        p.decoder = before+(delta*ratio if mode == 'scale' else adjusted)
    change = p.decoder-before
    info['old_drift'] = round(float(np.mean((p.latent[:start]@change)**2)), 9)
    info['new_distortion'] = round(float(np.mean((p.latent[start:]@(change-delta))**2)), 9)
    return p, info


def study(seed, line, trace):
    source = softmax(np.array(line['state']['heads'])).reshape(-1, 2, 4, 4)
    pool = Pool(seed)
    pool.expand(24)
    pool.practice(0, source[:24], 45, 'replay')
    require(digest(pool.save()) == line['metrics']['sleep']['checkpoint'], 'wrong AS origin')
    pool.practice(0, source[:24], 55, 'replay')
    baseline = pool.save()
    initial = probabilities(pool.weights()).argmax(-1) == labels(range(24), True)
    exposure = np.bincount([r['i'] for r in trace if r['accepted']], minlength=48)
    rare = np.argsort(exposure[:24], kind='stable')[:6]
    data = {}
    timings = {}
    for mode in ARMS:
        book, records = baseline, []
        private = [pool.weights()]
        start_time = perf_counter()
        for start in (24, 36):
            end = start+12
            p, row = branch(seed, book, source[:end], start, mode)
            book = p.save()
            # Exact private routing by known block, storing each version of the decoder.
            private.append(p.weights()[start:])
            w = np.vstack(private) if mode == 'private' else p.weights()
            pred = probabilities(w)
            hit = pred.argmax(-1) == labels(range(end), True)
            conf = pred.max(-1) >= .9
            row.update(seal=digest(book), old=int(hit[:24].sum()), rare=int(hit[rare].sum()),
                       changed=int(hit[2:24:3].sum()), lost=int((initial & ~hit[:24]).sum()),
                       later=int(hit[24:].sum()), middle=int(hit[24:36].sum()),
                       latest=int(hit[start:].sum()), unsafe=int((conf & ~hit).sum()),
                       abstain=int((~conf).sum()))
            records.append(row)
        timings[mode] = round(perf_counter()-start_time, 6)
        data[mode] = records
    require(all(data[m][0]['raw'] == data['raw'][0]['raw'] for m in ARMS
                if m not in ('cycle', 'anchor', 'slow', 'swap', 'pause', 'combined')), 'unpaired updates')
    require(data['combined'][0]['raw'] == data['anchor'][0]['raw'], 'anchor mismatch')
    probe = Pool.load(baseline)
    probe.expand(12)
    start_time = perf_counter()
    for _ in range(500):
        filter_change(probe.decoder, probe.latent[24:], probe.latent[:24])
    timings['filter_500'] = round(perf_counter()-start_time, 6)
    require(pool.save() == baseline, 'checkpoint changed')
    return dict(initial=int(initial.sum()), rare=rare.tolist(), arms=data), timings
