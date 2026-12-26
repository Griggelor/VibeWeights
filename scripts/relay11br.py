"""Leave-one-speaker-out transfer across architectures with an isolated reader."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from time import process_time_ns

import numpy as np

from voices11bm import material
from hearing11bo import samples
from vibeweights.campus11au import Learner
from vibeweights import relay11br as api

BUDGETS = (50, 100)
ARMS = ('base', 'labels', 'local200', 'logits', 'soft', 'linear', 'relay', 'swap', 'uninformed')
GROUPS = ('target', 'old')


def partition(x, voice, n):
    if n not in BUDGETS or voice not in range(6):
        raise ValueError('unknown partition')
    others = [v for v in range(6) if v != voice]
    parts = (samples(x, others, 0, 30), samples(x, others, 30, 35),
             samples(x, [voice], 0, 20), samples(x, [voice], 20, 20+n//10),
             samples(x, [voice], 30, 50), samples(x, others, 40, 50))
    if len({r.tobytes() for a, _ in parts for r in a}) != sum(len(a) for a, _ in parts):
        raise ValueError('overlap between recordings')
    return parts


def train(x, y, seed):
    rng = np.random.default_rng(seed)
    teacher = Learner(480, 10, seed, 80)
    for _ in range(40):
        for idx in np.split(rng.permutation(len(y)), 4):
            teacher.learn(x[idx], y[idx])
    if teacher.t != 160:
        raise AssertionError('training budget')
    return teacher.w


def states(weights, x):
    a, b, c, d = weights
    z = x @ a + b
    h = np.tanh(z)
    logits = h @ c + d
    p = np.exp(logits-logits.max(axis=1, keepdims=True))
    return z, h, logits, p/p.sum(axis=1, keepdims=True)


def timed(times, name, fn, *args):
    start = process_time_ns()
    result = fn(*args)
    times[name] = process_time_ns()-start
    return result


def fit(training, reserve, source, anchors, seed, times):
    rng = np.random.default_rng(seed+100000)
    x, y = anchors
    order = rng.permutation(len(x))
    x, y = x[order], y[order]
    base = timed(times, 'base', api.affine, training[0], np.eye(10)[training[1]])
    gate = timed(times, 'gate', api.affine, np.vstack((x, reserve)),
                 np.r_[np.ones(len(x)), -np.ones(len(reserve))][:, None])
    teacher = timed(times, 'teacher', train, *source, seed)
    null = timed(times, 'null_teacher', train, source[0], rng.permutation(source[1]), seed)
    z, h, logits, soft = timed(times, 'query', states, teacher, x)
    false_z = timed(times, 'null_query', states, null, x)[0]
    params = {'base': ()}
    params['local200'] = timed(times, 'local200', api.affine, source[0], np.eye(10)[source[1]])
    for name, response in [('labels', np.eye(10)[y]), ('soft', soft), ('logits', logits)]:
        params[name] = timed(times, name, api.affine, x, response)
    params['linear'] = timed(times, 'linear', api.folded, x, h, teacher[2:])
    for name, state, donor in [('relay', z, teacher), ('swap', np.roll(z, 1, axis=0), teacher),
                               ('uninformed', false_z, null)]:
        params[name] = timed(times, name, api.compress, x, state, donor[2:])
    return base, gate, params, teacher


def restart(base, gate, params, test, times):
    arrays = dict(w=base[0], b=base[1], g=gate[0], offset=gate[1], x=test)
    for name, weights in params.items():
        arrays.update({name+str(i): w for i, w in enumerate(weights)})
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        shutil.copyfile(api.__file__, folder/'reader.py')
        np.savez(folder/'input.npz', **arrays)
        subprocess.run([sys.executable, '-IB', 'reader.py', 'input.npz', 'out.npz'],
                       cwd=folder, check=True, timeout=30)
        with np.load(folder/'out.npz', allow_pickle=False) as output:
            results = {}
            for name in ARMS:
                scores, selected = timed(times, 'infer_'+name, api.predict, base, gate, params[name], test)
                actual = output[name], output[name+'_gate']
                if not np.array_equal(actual[0], scores) or not np.array_equal(actual[1], selected):
                    raise AssertionError('restart drift')
                results[name] = actual
    return results


def row(x, voice, seed, n):
    training, reserve, source, anchors, new, old = partition(x, voice, n)
    times = {}
    base, gate, params, teacher = fit(training, reserve[0], source, anchors, seed, times)
    order = np.random.default_rng(seed+200000).permutation(700)
    test = np.vstack((new[0], old[0]))[order]
    gold = np.r_[new[1], old[1]][order]
    external = timed(times, 'external_test', states, teacher, test)[2]
    donor_bytes = sum(w.nbytes for w in teacher)
    del teacher, training, reserve, source, anchors
    results = restart(base, gate, params, test, times)
    error = float(np.max(np.abs(api.apply(params['logits'], test) - api.apply(params['linear'], test))))
    if error > 1e-9:
        raise AssertionError('linear relay must equal logit teaching')
    before = results['base'][0].argmax(1) == gold
    active = results['relay'][1]
    results['external'] = (external, np.ones(len(test), dtype=bool))
    results['external_gated'] = (np.where(active[:, None], external, results['base'][0]), active)
    scores = {}
    for name, (value, chosen) in results.items():
        correct = value.argmax(1) == gold
        scores[name] = {}
        for group, mask in zip(GROUPS, (order < 200, order >= 200), strict=True):
            scores[name][group] = dict(correct=int((mask & correct).sum()),
                                       gained=int((mask & correct & ~before).sum()),
                                       lost=int((mask & ~correct & before).sum()),
                                       active=int((mask & chosen).sum()))
        if name in params:
            scores[name]['sha256'] = sha256(b''.join(w.tobytes() for w in (*base, *gate, *params[name]))).hexdigest()
    sizes = {k: sum(w.nbytes for w in val) for k, val in params.items()}
    sizes.update(base=sum(w.nbytes for w in base), gate=sum(w.nbytes for w in gate), donor=donor_bytes)
    return dict(voice=voice, seed=seed, n=n, scores=scores, bytes=sizes, max_error=error, cpu_ns=times)


def summary(rows, n):
    if (len(rows) != 18 or {(r['voice'], r['seed'], r['n']) for r in rows} !=
            {(i//3, 31800+i, n) for i in range(18)}):
        raise ValueError('incomplete trials')
    totals = {name: {part: {field: sum(r['scores'][name][part][field] for r in rows)
                            for field in ('correct', 'gained', 'lost', 'active')} for part in GROUPS}
              for name in (*ARMS, 'external', 'external_gated')}
    by_voice = {name: [sum(r['scores'][name]['target']['correct'] for r in rows if r['voice']==v)
                       for v in range(6)] for name in totals}
    hits = {name: d['target']['correct'] for name, d in totals.items()}
    donor_ok = (hits['external'] >= hits['base'] + 180 and
                sum(a>b for a, b in zip(by_voice['external'], by_voice['base'])) >= 5)
    passed = (donor_ok and hits['relay'] >= hits['base'] + 72 and
              all(hits['relay'] > hits[k] for k in ARMS if k not in ('relay', 'local200')) and
              totals['relay']['old']['lost'] <= min(45, totals['logits']['old']['lost']))
    medians = {k: int(np.median([r['cpu_ns'][k] for r in rows])) for k in rows[0]['cpu_ns']}
    return dict(totals=totals, by_voice=by_voice, donor_ok=donor_ok, passed=passed,
                median_cpu_ns=medians, rows=rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', type=Path, default=Path('data'))
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    x, _ = material(args.data)
    results = {}
    for n in BUDGETS:
        results[n] = summary([row(x, i//3, 31800+i, n) for i in range(18)], n)
        print(n, results[n]['donor_ok'], results[n]['passed'], results[n]['totals'], flush=True)
    report = dict(speech_sha256=sha256(x.tobytes()).hexdigest(), results=results,
                  passed=all(v['passed'] for v in results.values()))
    with args.out.open('x') as out:
        json.dump(report, out, sort_keys=True, allow_nan=False, separators=(',', ':'))
        out.write('\n')
