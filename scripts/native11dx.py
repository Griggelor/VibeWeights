"""PT11DX: fixed first-block ablations and a separately reloadable local projection."""
import argparse
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys
import time

import numpy as np

import study11du as du
from vibeweights.tensor11cn import parse_json
from vibeweights.triad11du import Frame, Head, design, parse, rank, rows, target


SEED = 1104
SPLITS = ('first', 'second')
CONTROLS = ('local', 'r2', 'local_input', 'local_random', 'local_shifted')
MAIN = 'local_r2'


def normalize(frame):
    return Frame(('Amy', 'Ben', 'Clem'), 'helps', frame.tokens)


def request(frame):
    names = iter(frame.people)
    text = ' '.join(next(names) if w == '#' else frame.verb if w == '*' else w
                    for w in frame.tokens)
    return text, frame.people, frame.verb


def reserve(second):
    cases, removed = du.reserve(second=second)
    forms = {}
    for _, form, text, _ in cases:
        original = parse(text, du.NAMES)
        frame = normalize(original)
        if original.blocked != frame.blocked or forms.setdefault(form, frame) != frame:
            raise ArithmeticError('normalization changed eligibility or template')
    frames = [forms[k] for k in range(12)]
    if removed or len(cases) != 864 or len(set(frames)) != 12:
        raise ArithmeticError('expected twelve distinct unseen templates')
    return frames, cases


def local_matrix(train, held):
    keys, x = design(train)
    # Fit the vocabulary on training frames alone. Project held-out words
    # onto those columns, with a separate three-row mean for each frame.
    y = np.array([[[row.get(k, 0.) for k in keys] for row in rows(f)] for f in held])
    return keys, np.concatenate((x, y-y.mean(axis=1, keepdims=True)))


def energy(x):
    return float(np.mean(np.sum(x*x, axis=-1)))


def scaled(x, n, reference):
    x = np.asarray(x, dtype=float)
    if x.ndim != 3 or x.shape[1] != 3 or not np.isfinite(x).all():
        raise ValueError('invalid features')
    x = x-x.mean(axis=1, keepdims=True)
    e = energy(x[:n])
    if not 0 < e < np.inf:
        raise ValueError('invalid training energy')
    return x*np.sqrt(reference/e)


def variants(local, native, inputs, n):
    if native.shape != inputs.shape or native.shape[:2] != local.shape[:2]:
        raise ValueError('incompatible feature shapes')
    e = energy(local[:n])
    block = scaled(native, n, e)
    shifted = block.copy()
    shifted[:n] = np.roll(block[:n], 1, axis=1)
    random = np.random.default_rng(SEED).standard_normal(block.shape)

    def combine(other):
        return np.concatenate((local, other), axis=2)

    return dict(local=local, r2=block, local_input=combine(scaled(inputs, n, e)),
                local_random=combine(scaled(random, n, e)), local_shifted=combine(shifted),
                local_r2=combine(block))


def ridge(x, labels):
    a = x.reshape(-1, x.shape[-1])
    y = labels.reshape(-1, 3)
    return a.T @ np.linalg.solve(a @ a.T+2*np.eye(len(a)), y)


def decisions(scores, frames):
    result = []
    for matrix, frame in zip(scores, frames, strict=True):
        order, gap = rank(matrix)
        result.append(frame.event(order) if not frame.blocked and gap > du.MARGIN else None)
    return result


def head(keys, w):
    return Head(tuple((k, *(round(float(a), 10) for a in v))
                      for k, v in zip(keys, w, strict=True)), du.MARGIN, True)


def learn(keys, arms, labels, held):
    n = len(labels)
    predictions = {}
    for name, x in arms.items():
        w = ridge(x[:n], labels)
        predictions[name] = decisions(x[n:] @ w, held)
        if name == MAIN:
            # Regress only the learned additive R2 contribution, not the
            # combined output. Preserve the joint model's local coefficients.
            d = len(keys)
            teacher = x[:n, :, d:] @ w[d:]
            student = head(keys, w[:d]+ridge(x[:n, :, :d], teacher))
            predictions['distilled'] = [student.predict(frame) for frame in held]
    return predictions, student


def score(pred, gold):
    correct = wrong = skipped = 0
    for p, g in zip(pred, gold, strict=True):
        if p is None:
            skipped += 1
        elif p == g:
            correct += 1
        else:
            wrong += 1
    return dict(correct=correct, wrong=wrong, skipped=skipped, cost=skipped+5*wrong,
                pin=du.lab.digest(pred))


def evaluate(frames, cases, pred, local=None):
    # Labels enter only here. Verify every original realization agrees on
    # the normalized roles, and reconstruct DU's three unordered pair calls.
    gold, answers, counts = {}, [], [0]*len(frames)
    for _, form, text, (a, v, b) in cases:
        f = parse(text, du.NAMES)
        ref = frames[form]
        expected = ref.event((f.people.index(a), f.people.index(b)))
        if f.verb != v or normalize(f) != ref or gold.setdefault(form, expected) != expected:
            raise ArithmeticError('inconsistent template labels')
        counts[form] += 1
        if local is not None:
            value = pred['local'][form]
            restored = None if value is None else f.event((ref.people.index(value[0]),
                                                          ref.people.index(value[2])))
            if local.predict(f) != restored:
                raise ArithmeticError('DU decision changed after normalization')
            for pair in combinations(du.NAMES, 2):
                answers.append(restored if restored and {restored[0], restored[2]} == set(pair)
                               else None)
    if set(counts) != {72}:
        raise ArithmeticError('template multiplicity changed')
    target_events = [gold[i] for i in range(len(frames))]
    result = {k: score(p, target_events) for k, p in pred.items()}
    if local is not None:
        result['local']['du_pair_pin'] = du.lab.digest(answers)
    return result


def improves(row, controls):
    return all(row['correct'] > r['correct'] and row['wrong'] <= r['wrong'] for r in controls)


def measure(front):
    from features11dx import FRONT, MLP, features
    data = du.material()
    train = [normalize(f) for f, _, _ in data]
    sets = [reserve(second) for second in (False, True)]
    held = [f for frames, _ in sets for f in frames]
    if len(set(train)) != 48 or set(train).intersection(held):
        raise ArithmeticError('training overlap or size')
    keys, local = local_matrix(train, held)
    native, inputs = [], []
    with features(front) as extract:
        for i, f in enumerate(train+held, 1):
            args = request(f)
            native.append(extract(*args))
            inputs.append(extract.inputs(*args))
            if i % 12 == 0:
                print('VWINFO DX frames', i, flush=True)
        work = extract.stats
    native, inputs = np.stack(native), np.stack(inputs)
    if (native.shape != (72, 3, 4096) or work['calls'] != 72 or work['routed_macs'] <= 0
            or np.array_equal(native, inputs)):
        raise ArithmeticError('missing native execution')
    n = len(train)
    arms = variants(local, native, inputs, n)
    labels = np.eye(3)[np.stack([target(*e) for e in data])]-1/3
    predictions, student = learn(keys, arms, labels, held)
    reference = Head.fit(data, margin=du.MARGIN)
    if (sha256(reference.pack()).hexdigest() != du.PINS['context']
            or predictions['local'] != [reference.predict(f) for f in held]):
        raise ArithmeticError('local ridge disagrees with pinned DU head')
    results = {}
    for i, (frames, cases) in enumerate(sets):
        pred = {k: p[12*i:12*(i+1)] for k, p in predictions.items()}
        results[SPLITS[i]] = evaluate(frames, cases, pred, reference)
    raw = student.pack()
    report = dict(schema='vw-dx-1', front=FRONT, mlp=MLP, local=du.PINS['context'],
                  train=n, per_split=12, shared_templates=len(set(held[:12]) & set(held[12:])),
                  margin=du.MARGIN, ridge=2, seed=SEED, work=work, local_width=len(keys),
                  extra_width=4096, surfaces=du.lab.digest([f.tokens for f in train+held]),
                  features={k: sha256(x.astype('<f4').tobytes()).hexdigest()
                            for k, x in [('input', inputs), ('r2', native)]},
                  train_energy={k: round(energy(x[:n]), 10) for k, x in arms.items()},
                  results=results, student=sha256(raw).hexdigest(), bytes=len(raw),
                  improves=all(improves(r[MAIN], [r[k] for k in CONTROLS])
                               for r in results.values()),
                  transfer_improves=all(improves(r['distilled'], [r['local']])
                                        for r in results.values()))
    return report, raw


def verify(front, root):
    if (front.exists() or front.is_symlink() or 'features11dx' in sys.modules
            or any(k in sys.modules for k in ('torch', 'transformers', 'mlx', 'mlx_vlm'))
            or {p.name for p in root.iterdir()} - {'native.json', 'distilled.du', 'verified.json'}):
        raise ValueError('remove the detached block and caches, then start a clean process')
    source = (root/'native.json').read_bytes()
    report = parse_json(source)
    model = Head.load(root/'distilled.du', report['student'])
    results = {}
    for i, split in enumerate(SPLITS):
        frames, cases = reserve(bool(i))
        answers = [model.predict(f) for f in frames]
        result = evaluate(frames, cases, dict(distilled=answers))['distilled']
        if result != report['results'][split]['distilled']:
            raise ArithmeticError('distilled decisions changed after restart')
        results[split] = result
    verified = dict(student=report['student'], source=sha256(source).hexdigest(),
                    results=results, block_calls=0)
    raw = json.dumps(verified, sort_keys=True, allow_nan=False, separators=(',', ':'))+'\n'
    path = root/'verified.json'
    if path.exists():
        if path.read_bytes() != raw.encode():
            raise ArithmeticError('verification drift')
        print('VWVERIFY replay', sha256(raw.encode()).hexdigest())
    else:
        with path.open('xb') as f:
            f.write(raw.encode())
        print('VWVERIFY report', raw.rstrip())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['run', 'replay', 'verify'])
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--front', required=True, type=Path)
    args = parser.parse_args()
    start = time.perf_counter()
    if args.stage == 'verify':
        verify(args.front, args.out)
    else:
        args.out.mkdir(exist_ok=True)
        report, raw = measure(args.front)
        path = args.out/'distilled.du'
        if args.stage == 'run':
            with path.open('xb') as f:
                f.write(raw)
        elif path.read_bytes() != raw:
            raise ArithmeticError('student bytes differ')
        du.lab.emit(args.out/'native.json', report, args.stage == 'replay')
    if sys.platform.startswith('linux'):
        import resource
        print('VWINFO DX seconds', round(time.perf_counter()-start, 3),
              'peak_rss_kib', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


if __name__ == '__main__':
    main()
