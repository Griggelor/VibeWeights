"""Persist two VibeWeights heads, and measure sharing through the actual Environment."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
import time

import numpy as np

import first11cy as cy
import relations11cz as cz
from vibeweights.environment import Environment, Signal
from vibeweights.reader11db import ContextExpert, Reader, Trunk
from vibeweights.tensor11cn import parse_json


FRONT = 'df3df67eac9bb2a2a3efbec94aa78f2789d431fe1da19e81caf8b9510a291fd9'
MLP = '78cbb3dbd154597c862780255b3c82263eda4b24cfd00e58adb7bb1caeeeaa5a'
CZ = 'bdb3da4750d629641d4d6cdcb7166f599e790f69d1706d93e6be2e438b5919a0'
NAMES = ('answer', 'negative')


def cases():
    rows = sorted(cz.cases(), key=lambda row: sha256(row[1].encode()).digest())
    groups, texts, labels = zip(*rows)
    train = np.array(groups) == 'train'
    neg = [int(' not ' in t.split('Check whether ')[-1].split('Test the claim that ')[-1])
           for t in texts]
    if train.sum() != 128 or sum(neg) != 160 or len(rows) != 320:
        raise ArithmeticError('input change')
    return train, texts, dict(answer=np.array(labels), negative=np.array(neg))


def reference(x, train, labels):
    # Retain the original CZ dual computation for comparison to saved affine weights.
    if labels.max() == 3:
        return cz._predict(x, train, labels[train])
    data = x.astype(float)
    data /= np.linalg.norm(data, axis=1, keepdims=True)
    data -= data[train].mean(axis=0)
    design = data[train]
    targets = np.where(labels[train], 1., -1.)
    scores = (data[~train] @ design.T) @ np.linalg.solve(
        design @ design.T + .01*np.eye(len(design)), targets)
    return np.where(abs(scores) <= 1e-10, cz.PASS, (scores > 0).astype(int))


def fit(root, trunk):
    train, texts, targets = cases()
    stats = {}
    front = trunk.front
    matrix = cy.select(texts, front, lambda x, ids: dict(
        complete=front.read(front.block(x)[1])), stats)['complete']
    files = {}
    for name in NAMES:
        labels = targets[name]
        model = Reader.fit(name, trunk.origin, matrix[train], labels[train])
        body = model.pack()
        decisions = reference(matrix, train, labels)
        expected = sha256(decisions.astype('u1').tobytes()).hexdigest()
        if name == 'answer' and expected != CZ:
            raise ArithmeticError('changed CZ baseline')
        files[name] = dict(bytes=len(body), pin=sha256(body).hexdigest(),
                           predictions=expected, correct=int((decisions == labels[~train]).sum()))
        with (root/(name+'.vw')).open('xb') as f:
            f.write(body)
    with (root/'readers.json').open('x') as f:
        json.dump(dict(readers=files, origin=trunk.origin, work=stats), f, sort_keys=True)


def call(experts, text, names, scope='lab'):
    request = [Signal(scope, 'db.text', tuple(text.encode('ascii')))]
    request += [Signal(scope, 'db.ask.'+name, (1,)) for name in names]
    # No fact validator. Even correct answers are only proposals.
    result = Environment(experts, {}).run(request, ('lab', 'db.out.answer'))
    if (result['faults'] or result['value'] is not None or len(result['facts']) != len(request)
            or result['status'] != 'STAGNATION'):
        raise ArithmeticError('invalid isolation or premature release')
    replies = {}
    for item in result['hypotheses']:
        key = item['topic'].removeprefix('db.out.')
        if (item['scope'] != scope or item['topic'] != 'db.out.'+key or key not in names
                or key in replies or len(item['values']) != 1):
            raise ArithmeticError('unexpected reply')
        replies[key] = item['values'][0]
    return replies


def measure(trunk, services, texts, names):
    start = time.perf_counter()
    calls, tokens = trunk.calls, trunk.positions
    outputs = [call(services, text, names) for text in texts]
    costs = dict(calls=trunk.calls-calls, positions=trunk.positions-tokens)
    return outputs, costs, round(time.perf_counter()-start, 4)


def exercise(root, trunk):
    meta = parse_json((root/'readers.json').read_bytes())
    train, texts, targets = cases()
    tests = [t for t, keep in zip(texts, ~train, strict=True) if keep]
    heads = [Reader.load(root/(key+'.vw'), meta['readers'][key]['pin']) for key in NAMES]
    if tuple(h.name for h in heads) != NAMES or meta['origin'] != trunk.origin:
        raise ArithmeticError('wrong head binding')
    shared = [ContextExpert('both', 'lab', trunk, heads)]
    separate = [ContextExpert(h.name, 'lab', trunk, [h]) for h in heads]
    if call(shared, tests[0], ()) or call(shared, tests[0], NAMES, 'elsewhere') or trunk.calls:
        raise ArithmeticError('unexpected activation')
    decisions, work, seconds = measure(trunk, shared, tests, NAMES)
    if work['calls'] != len(tests):
        raise ArithmeticError('expected one call per input')
    for key in NAMES:
        pred = np.array([d.get(key, cz.PASS) for d in decisions], dtype='u1')
        old = meta['readers'][key]
        if (sha256(pred.tobytes()).hexdigest() != old['predictions']
                or int((pred == targets[key][~train]).sum()) != old['correct']
                or (key == 'answer' and old['predictions'] != CZ)):
            raise ArithmeticError('individual decisions changed for '+key)
    sample = tests[:16]
    paired, together, ts = measure(trunk, shared, sample, NAMES)
    apart, split, td = measure(trunk, separate, sample, NAMES)
    after, removed, tr = measure(trunk, separate[1:], sample, NAMES)
    if (paired != decisions[:16] or paired != apart or together['calls'] != 16
            or removed != together or split != {k: 2*v for k, v in together.items()}
            or any('answer' in a or a.get('negative') != p.get('negative')
                   for a, p in zip(after, paired, strict=True))):
        raise ArithmeticError('shared, independent or withdrawn result differs')
    if any(m in sys.modules for m in ('torch', 'mlx', 'transformers', 'mlx_vlm')):
        raise ArithmeticError('foreign runtime detected')
    if sys.platform.startswith('linux'):
        import resource
        print('VWINFO peak_rss_kib', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    print('VWINFO seconds all paired separate removed', seconds, ts, td, tr)
    return dict(**meta, front=FRONT, mlp=MLP, test=len(tests), inactive_calls=0, published=0,
                all_shared=work, sample=dict(shared=together, separate=split, removed=removed))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('stage', choices=['fit', 'run', 'replay'])
    args = parser.parse_args()
    root = args.out
    trunk = Trunk(root, FRONT, MLP)
    if args.stage == 'fit':
        fit(root, trunk)
        return
    report = exercise(root, trunk)
    text = json.dumps(report, sort_keys=True, separators=(',', ':'), allow_nan=False)
    raw = (text+'\n').encode()
    file = root/'sharing.json'
    if args.stage == 'run':
        with file.open('xb') as f:
            f.write(raw)
        print('VWRESULT report', text)
    else:
        if raw != file.read_bytes():
            raise ArithmeticError('restart drift')
        print('VWRESULT replay', sha256(raw).hexdigest())


if __name__ == '__main__':
    main()
