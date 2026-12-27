"""Continuous FP64 comparison of four detached R2 blocks on two prepared probes.

Both paths use the same token inventory, decoded FP32 context, PLE and mixer
parameters and FP32 PLE rows. W8 embeddings and packed MLPs are decoded afresh
for FP64. No FP32 activation seeds a reference stage. This checks our equations,
not agreement with an original model runtime, tokenizer or unquantized weights.
"""
import argparse
from hashlib import sha256
from pathlib import Path
import sys
import time

import numpy as np

import depth11cy as lab
from matching11df import emit
from native_donor11cr import reference_r2
import oracle11cy
import oracle11di
from vibeweights.tensor11cn import SafeTensorSet, parse_json


LIMIT = 1e-4
STAGES = ('mixed', 'branch', 'residual', 'mlp', 'inject')


def start64(front, ids):
    rows = [front.rows[i] for i in ids]
    words, scales, biases = (part[rows] for part in front.table)
    codes = np.stack([(words >> shift) & 255 for shift in (0, 8, 16, 24)], axis=-1)
    values = codes.reshape(len(ids), -1, 64).astype(float)*scales[..., None] + biases[..., None]
    return np.repeat(values.reshape(len(ids), 1, -1), front.cfg['hc_count'], axis=1)


def read64(front, x):
    t, c, d = x.shape
    w = front.mixer
    rms = np.sqrt(np.linalg.norm(x, axis=2, keepdims=True)**2/d + front.cfg['rms_norm_eps'])
    u = (x/rms).reshape(t, c*d)*(1 + w['hc_norm.weight'].astype(float))
    small = u @ w['input_mix_weight_down.weight'].astype(float).T / c
    hidden = small*np.exp(-np.logaddexp(0., -small))
    logits = hidden @ w['input_mix_weight_up.weight'].astype(float).T
    return (u*np.exp(-np.logaddexp(0., -logits))).reshape(t, c, d).mean(axis=1)


def _checked(x, dtype, shape, where):
    if x.dtype != dtype or x.shape != shape or not np.isfinite(x).all():
        raise ArithmeticError(f'invalid {where}: expected finite {dtype} {shape}')
    return x


def _routes(ids, count):
    a = np.asarray(ids)
    if (a.shape != (count, 8) or a.dtype.kind not in 'iu' or np.any(a < 0)
            or any(len(set(row)) != 8 for row in a)):
        raise ArithmeticError('invalid ordered top-8')
    return a.tolist()


def sequence(front, root, record, lookup, ids):
    """Retain all checkpoints through the final readout for prefix and replay checks."""
    t, c, d = len(ids), front.cfg['hc_count'], front.cfg['hidden_size']
    shape = (t, c, d)
    paths = ({}, {})
    routes = ([], [])

    def save(name, a, b, expected=shape):
        paths[0][name] = _checked(a, np.float32, expected, 'FP32 '+name)
        paths[1][name] = _checked(b, np.float64, expected, 'FP64 '+name)

    x, ref = front.start(ids), start64(front, ids)
    save('embedding', x, ref)
    for i, oracle in enumerate((oracle11cy, oracle11cy, oracle11cy, oracle11di)):
        w = front.weights[i]
        key = f'block{i+1}.'
        if i == 1:
            x = lab.pe.ple(x, ids, w, front.cfg, lookup)
            ref = lab.reference_ple(ref, ids, w, front.cfg, lookup)
            save(key+'ple', x, ref)
        pre, output, trace = front.block(x[None], i, augmented=i == 1)
        stages = oracle.reference(ref, w, front.cfg)
        for name in STAGES:
            expected = shape if name == 'residual' else (t, c if name == 'inject' else d)
            save(key+name, pre[name][0], stages[name], expected)

        # Front.block exposes only the injected state. Repeat its batched MLP
        # on the very same input to measure the branch before residual addition.
        branch, repeat = front.mlps[i].forward(pre['mlp'][0], norm_topk_prob=True)
        if (not np.array_equal(trace.indices, repeat.indices)
                or not np.array_equal(output, lab.cy.inject(pre, branch))):
            raise ArithmeticError('nonrepeatable native MLP or injection')
        routes[0].append(_routes(trace.indices, t))
        file = root/f'mlp{i}.safetensors'
        with SafeTensorSet([file], expected={file: record['mlps'][i]['pin']}) as source:
            rows = [reference_r2(source, i, v, True) for v in stages['mlp']]
        routes[1].append(_routes([r[1] for r in rows], t))
        y = np.stack([_checked(r[0], np.float64, (d,), 'FP64 expert output') for r in rows])
        save(key+'moe', branch, y, (t, d))
        x = output[0]
        ref = stages['residual'] + stages['inject'][..., None]*y[:, None, :]
        save(key+'output', x, ref)
        save(key+'readout', front.read(output)[0], read64(front, ref), (t, d))
    return paths, routes


def compare(left, right, count):
    """Worst per-token relative L2, so a long or high-energy row cannot hide drift."""
    if not left or left.keys() != right.keys():
        raise ArithmeticError('missing checkpoints')
    errors, failures = {}, []
    for key, actual in left.items():
        ref = right[key]
        if len(actual) < count or len(ref) != count or actual.shape[1:] != ref.shape[1:]:
            raise ArithmeticError('nonmatching checkpoint shapes')
        values = [lab.first.relative(a, b.astype(float)) for a, b in zip(actual[:count], ref, strict=True)]
        errors[key] = max(values)
        failures.extend(dict(stage=key, token=i, error=v) for i, v in enumerate(values) if v >= LIMIT)
    return dict(max_error=max(errors.values()), errors=errors, failures=failures)


def digest(states):
    # Preserve the low bits of FP64 through replay, unlike first11cy.digest.
    h = sha256()
    for key, a in states.items():
        h.update(key.encode('ascii')+b'\0')
        h.update(a.astype(a.dtype.newbyteorder('<'), copy=False).tobytes())
    return h.hexdigest()


def differences(left, right):
    return [[i+1, j] for i, (a, b) in enumerate(zip(left, right, strict=True))
            for j, row in enumerate(b) if a[j] != row]


def verify(front, root, record, lookup):
    if front.depth != 4 or lab.LONG[:len(lab.PRIMARY)] != lab.PRIMARY:
        raise ValueError('expected four blocks and nested probes')
    cases = {}
    for name, ids in [('primary', lab.PRIMARY), ('long', lab.LONG)]:
        paths, routes = sequence(front, root, record, lookup, ids)
        result = compare(*paths, len(ids))
        result.update(tokens=ids, top8_fp32=routes[0], top8_fp64=routes[1],
                      routing_mismatches=differences(*routes),
                      fp32_sha256=digest(paths[0]), fp64_sha256=digest(paths[1]))
        cases[name] = result
        if name == 'primary':
            short, short_routes = paths, routes
    for i, name in enumerate(('prefix_fp32', 'prefix_fp64')):
        cases[name] = compare(paths[i], short[i], len(lab.PRIMARY))
        cases[name]['routing_mismatches'] = differences(routes[i], short_routes[i])
    return dict(accepted=all(not v['failures'] and not v['routing_mismatches'] for v in cases.values()),
                max_error=max(v['max_error'] for v in cases.values()), strict_relative_limit=LIMIT,
                metric='max per-token relative L2, denominator floor 1e-14; ordered top-8 exact',
                shared='decoded FP32 context, PLE and mixer parameters, PLE rows, token inventory',
                **cases)


def run(root, replay):
    start = time.perf_counter()
    meta = parse_json((root/'recipe.json').read_bytes())
    record = meta['record']
    front = lab.cy.Front(root, record)
    lookup = lab.load_rows(root/'rows.vw', meta['table'], lab.plan(front))
    technical = verify(front, root, record, lookup)
    emit(root/'report.json', dict(**meta, technical=technical), replay)
    if sys.platform.startswith('linux'):
        import resource
        print('VWINFO timing', round(time.perf_counter()-start, 3),
              'peak_rss_kib', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument('--run', action='store_true')
    modes.add_argument('--replay', action='store_true')
    args = parser.parse_args()
    run(args.out, args.replay)
