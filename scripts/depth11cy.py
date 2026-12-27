"""Second and third linear R2 blocks with a bounded, detached n-gram table."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
import time

import numpy as np

import first11cy as first
import relations11cz as cz
from vibeweights import front11cy as cy, ple11cy as pe, ple_store11cy as store
from vibeweights.tensor11cn import parse_json


_ROW = np.dtype([('address', '<u4', (2,)), ('vector', '<f4', (128,))])
PRIMARY = [65, 66]
LONG = [65, 66, 67, 65, 66, 67]


def plan(front):
    """No labels or split labels enter this union of addresses."""
    addresses = set()
    for seq in [PRIMARY, LONG, *[front.tokenize(t) for _, t, _ in cz.cases()]]:
        for row in pe.ple_rows(seq, front.cfg, front.weights[1]):
            addresses.update(row)
    if not 0 < len(addresses) <= store.MAX_ROWS:
        raise ValueError('table budget exceeded')
    return addresses


def save_rows(path, addresses, files):
    if not addresses:
        raise ValueError('empty PLE table')
    store._plan(addresses, range(128))
    visited, seen, size = set(), {}, 0
    for p in files:
        if p.name in visited:
            raise ValueError('duplicate shard')
        visited.add(p.name)
        size += p.stat().st_size
        batch = store.read_shard(p, addresses)
        if (not batch.keys() <= addresses or any(
                not isinstance(v, np.ndarray) or v.shape != (128,) or v.dtype != np.float32
                or not np.isfinite(v).all() for v in batch.values())):
            raise ValueError('unexpected address or vector')
        if batch.keys() & seen.keys():
            raise ValueError('overlapping rows')
        seen.update(batch)
        print('checked', p.name, len(batch), flush=True)
    if visited != store.SHARDS.keys() or seen.keys() != addresses:
        raise ValueError('incomplete table')
    data = np.empty(len(seen), dtype=_ROW)
    for i, key in enumerate(sorted(seen)):
        data[i] = key, seen[key]
    blob = data.tobytes()
    with path.open('xb') as f:
        f.write(blob)
    return dict(sha256=sha256(blob).hexdigest(), bytes=len(blob), rows=len(seen),
                payload_read=80*len(seen), verified=size)


def load_rows(path, expected, addresses):
    with path.open('rb') as f:
        raw = f.read(store.MAX_ROWS*_ROW.itemsize+1)
    if (len(raw) != len(addresses)*_ROW.itemsize or len(raw) != expected['bytes']
            or len(addresses) != expected['rows'] or not addresses or len(addresses) > store.MAX_ROWS
            or sha256(raw).hexdigest() != expected['sha256']):
        raise ValueError('invalid PLE snapshot')
    rows = np.frombuffer(raw, _ROW)
    if not np.isfinite(rows['vector']).all():
        raise ValueError('nonfinite table')
    data = {tuple(map(int, row['address'])): row['vector'] for row in rows}
    if data.keys() != addresses:
        raise ValueError('row set mismatch')

    def lookup(shard, index):
        try:
            return data[shard, index]
        except KeyError as e:
            raise ValueError('PLE address outside the detached inventory') from e

    return lookup


def reference_ple(x, ids, w, cfg, lookup):
    """FP64 on the check prefix. Address from stored constants, direct delayed taps."""
    if len(ids) != len(x):
        raise ValueError('mismatched token count')
    if cfg['eos_token_id'] in ids:
        raise ValueError('reference does not cover internal EOS')
    t, c, d = x.shape
    constants = [w['ple.ple_embedding.'+k].astype(object) for k in
                 ('layer_multipliers', 'ngram_heads_offsets', 'ngram_heads_vocab_sizes')]
    seq = [cfg['eos_token_id']]*2 + ids
    triples = np.array([seq[i:i+3][::-1] for i in range(t)], dtype=object)*constants[0]
    pairs = triples[:, 0] ^ triples[:, 1]
    codes = np.repeat(np.column_stack([pairs, pairs ^ triples[:, 2]]), 8, axis=1)
    addr = codes % constants[2] + constants[1]
    emb = np.stack([np.concatenate([lookup(*divmod(int(i), 1250028)) for i in line])
                    for line in addr]).astype(float)

    def wr(k):
        return w['ple.'+k+'.weight'].astype(float)

    def norm(y, name):
        return ((1+wr('norm_'+name).reshape(c, d))*y /
                np.sqrt(np.linalg.norm(y, axis=2, keepdims=True)**2/d+cfg['rms_norm_eps']))

    key = norm((emb @ wr('key_proj').T).reshape(t, c, d), 'key')
    dot = np.einsum('tcd,tcd->tc', key, norm(x.astype(float), 'query'))/np.sqrt(d)
    gate = 1/(1+np.exp(-np.sign(dot)*np.sqrt(np.clip(abs(dot), 1e-6, None))))
    value = (emb @ wr('value_proj').T)[:, None, :]*gate[:, :, None]
    features = norm(value, 'conv')
    stacked = np.zeros_like(features)
    taps = wr('conv1d').reshape(c, d, -1)
    for i in range(t):
        for j in range(taps.shape[2]):
            pos = i-3*(taps.shape[2]-1-j)
            if pos >= 0:
                stacked[i] += features[pos]*taps[:, :, j]
    return x + value + stacked/(1+np.exp(-stacked))


def verify(front, root, record, lookup):
    x = front.start(PRIMARY)
    blocks = []
    for i in range(3):
        if i == 1:
            x = pe.ple(x, PRIMARY, front.weights[1], front.cfg, lookup)
        x, data = first.verify(front, root, record, i, x)
        blocks.append(data)
    longer = front.start(LONG)
    ys = front.block(longer[None])[1][0]
    z = pe.ple(ys, LONG, front.weights[1], front.cfg, lookup)
    ref = reference_ple(ys, LONG, front.weights[1], front.cfg, lookup)
    error = first.relative(z, ref)
    effect = first.relative(z, ys)
    downstream = front.block(z[None], 1, augmented=True)[1]
    last = front.block(downstream, 2)[1]
    prefix_error = first.relative(last[0, :len(PRIMARY)], x)
    if not (error < 1e-4 and prefix_error < 1e-4 and effect > 1e-4):
        raise ArithmeticError(f'invalid PLE path {error}, prefix {prefix_error}, effect {effect}')
    return dict(blocks=blocks, ple_error=error, ple_effect=effect, prefix_error=prefix_error,
                final=first.digest(front.read(x[None])))


def study(front, lookup):
    stats = dict(routed_macs=[0]*3)
    experts = [set() for _ in range(3)]

    def transform(x, ids):
        states = {}
        for i in range(3):
            if i == 1:
                x = np.stack([pe.ple(row, seq, front.weights[1], front.cfg, lookup)
                              for row, seq in zip(x, ids, strict=True)])
            _, x, trace = front.block(x, i, augmented=i == 1)
            stats['routed_macs'][i] += int(trace.macs)
            experts[i].update(trace.experts_executed)
            states[str(i+1)] = front.read(x)
        return states

    results = cz.run(lambda texts: first.select(texts, front, transform, stats))
    stats['distinct_experts'] = [len(v) for v in experts]
    results['work'] = stats
    one, two, three = [results['features'][k] for k in '123']
    results['accepted'] = all(three['correct'] > v['correct']
                              and three['unsupported'] <= v['unsupported']
                              and all(three['by_split'][k] >= v['by_split'][k] for k in three['by_split'])
                              for v in (one, two, results['ngrams']))
    return results


def prepare(root, record, files):
    front = cy.Front(root, record, audit=first.audit_weights)
    addresses = plan(front)
    print('planned rows', len(addresses), flush=True)
    rows = save_rows(root/'rows.vw', addresses, files)
    data = dict(record=record, table=rows)
    with (root/'recipe.json').open('x', encoding='utf-8') as f:
        json.dump(data, f, allow_nan=False, sort_keys=True)


def run(root, replay):
    start = time.perf_counter()
    meta = parse_json((root/'recipe.json').read_bytes())
    record = meta['record']
    front = cy.Front(root, record)
    lookup = load_rows(root/'rows.vw', meta['table'], plan(front))
    technical = verify(front, root, record, lookup)
    print('VWINFO depth verified', technical, flush=True)
    results = study(front, lookup)
    data = dict(**meta, technical=technical, relations=results)
    path = root/'report.json'
    if any(m in sys.modules for m in ('torch', 'mlx', 'transformers', 'mlx_vlm')):
        raise ArithmeticError('external runtime detected')
    if replay:
        if data != parse_json(path.read_bytes()):
            raise ArithmeticError('restart drift')
        print('VWRESULT replay', sha256(path.read_bytes()).hexdigest())
    else:
        text = json.dumps(data, allow_nan=False, separators=(',', ':'))
        with path.open('xb') as f:
            f.write((text+'\n').encode())
        print('VWRESULT report', text)
    if sys.platform.startswith('linux'):
        import resource
        print('VWINFO timing', round(time.perf_counter()-start, 3),
              'peak_rss_kib', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument('--model-dir', type=Path)
    modes.add_argument('--run', action='store_true')
    modes.add_argument('--replay', action='store_true')
    args = parser.parse_args()
    if args.model_dir:
        record = cy.export(args.model_dir, args.out, depth=3)
        prepare(args.out, record, (args.model_dir/name for name in store.SHARDS))
    else:
        run(args.out, args.replay)
