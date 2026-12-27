"""Direct, offline weight import and detached restart. No donor program is loaded."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys
import time

import numpy as np

from vibeweights import bf16_11cq as cq, moe11co as co, native11cr as cr
from vibeweights.expert11cp import compare, verify_environment
from vibeweights.tensor11cn import SafeTensorSet, parse_json
import meaning11cs


def probes():
    return np.random.default_rng(116314).standard_normal((12, 2048)).astype(np.float32)


def sigmoid(x):
    return 0.5 + 0.5*np.tanh(0.5*x)


def control(x, gu, down, mask=None):
    g, u = np.split(x.astype(float) @ gu.astype(float).T, 2, axis=-1)
    z = g*sigmoid(g)*u
    if mask is not None:
        z *= mask
    return z @ down.astype(float).T


def decode(store, stem, bits, slot=None):
    # Independent reference: extract codes through unsigned integer division.
    def get(key):
        name = stem+'.'+key
        return store[name] if slot is None else store.slice(name, slot)
    words, s, b = get('weight'), get('scales'), get('biases')
    digits = [(words // np.uint32(1 << bit)) % (1 << bits) for bit in range(0, 32, bits)]
    dense = np.stack(digits, axis=-1).reshape(len(words), -1).astype(float)
    repeat = dense.shape[1]//s.shape[1]
    return np.repeat(s, repeat, axis=1)*dense + np.repeat(b, repeat, axis=1)


def routed_expert(store, layer, eid, x):
    stem = f'L{layer:02d}.'
    for key in store:
        if not (key.startswith(stem) and key.endswith('.remap')):
            continue
        slot = int(store[key][eid])
        base = key[:-6]
        if slot < store.shape(base+'.active')[0]-1:
            y = control(x, decode(store, base+'.gu', 4, slot), decode(store, base+'.dn', 4, slot),
                        store.slice(base+'.active', slot))
            return y + (store.slice(stem+'bias', eid) if stem+'bias' in store else 0)
    raise ValueError('missing selected live expert')


def reference_r2(store, layer, x, norm):
    prefix = cr.layer_prefix(layer)
    logits = store[prefix+'gate.weight'].astype(float) @ x.astype(float)
    ids = sorted(range(len(logits)), key=lambda i: -logits[i])[:8]
    prob = np.exp(logits-logits.max())
    scales = prob[ids]/(prob[ids].sum() if norm else prob.sum())
    experts = [routed_expert(store, layer, i, x) for i in ids]
    routed = scales @ np.stack(experts)
    g, u, down = [decode(store, prefix+'shared_expert.'+k+'_proj', 8)
                  for k in ('gate', 'up', 'down')]
    selector = decode(store, prefix+'shared_expert_gate', 8)
    shared = control(x, np.vstack([g, u]), down)*sigmoid(selector @ x.astype(float))
    return routed+shared, ids, experts[0]


def check(y, expected):
    err = float(np.linalg.norm(y.astype(float)-expected)/max(1e-12, np.linalg.norm(expected)))
    if not err <= 1e-4 or not np.any(expected):
        raise AssertionError(f'no signal or relative error {err}')
    return err


def save_expert(expert, x, expected, out):
    blob = expert.pack()
    with (out/'expert.vw').open('xb') as f:
        f.write(blob)
    return dict(sha256=sha256(blob).hexdigest(), bytes=len(blob),
                relative_error=check(expert(x[0]), expected),
                heads=compare(expert, x),
                environment=verify_environment(expert, x[0], expected.astype(np.float32)))


def execute(family, root, out, layer, expert_id):
    x = probes()
    if family == 'u17d':
        path = root/cr.SMALL
        if not (0 <= layer < 36 and 0 <= expert_id < 256):
            raise ValueError('unsupported local index')
        with cr.donor_files([path]) as f:
            op = cq._extract(f, layer, expert_id)
            original = op(x)
            used = f.bytes_read
            p = f'core_ops.L{layer:02d}.'
            ref = control(x, f.slice(p+'gate_up', expert_id), f.slice(p+'down', expert_id))
            check(original, ref)
            return dict(outputs=[sha256(original.astype('<f4').tobytes()).hexdigest()], revision=cr.U17D, source_sha256=cq.U17D_SHA256,
                        read=used, verified=f.hashed_bytes, selected=expert_id,
                        channels=op.channels, expert=save_expert(op, x, ref[0], out))

    path = out/'mlp.safetensors'
    model, digest, costs = cr.export_layer(root, layer, path)
    norm = True if model.declared_norm is None else model.declared_norm
    if model.branch.mode != 'nofallback' or model.branch.has_shared_delta:
        raise ValueError('reference requires unchanged dense shared weights and nofallback')
    result, trace = model.forward(x, norm_topk_prob=norm)
    alt, _ = model.forward(x, norm_topk_prob=not norm)
    with SafeTensorSet([path], expected={path: digest}) as f:
        ref, ids, first = reference_r2(f, layer, x[0], norm)
    if ids != trace.indices[0].tolist():
        raise AssertionError('top-k changed relative to double precision')
    op = model.branch.detach(ids[0])
    def transform(batch):
        return model.forward(batch, norm_topk_prob=norm)[0]
    report = dict(outputs=[sha256(a.astype('<f4').tobytes()).hexdigest() for a in (op(x), result)],
                  revision=cr.R2, source_sha256={k: cr.DIGESTS[k] for k in costs['files']},
                  layer_sha256=digest, layer_bytes=path.stat().st_size, extraction=costs,
                  active=len(model.branch.live_ids), top8=ids, norm=norm, declared=model.declared_norm,
                  norm_relative_difference=float(np.linalg.norm(alt-result)/np.linalg.norm(result)),
                  expert_count=len(trace.experts_executed), matrix_macs=trace.macs,
                  relative_error=check(result[0], ref), selected=ids[0],
                  expert=save_expert(op, x, first, out), heads=compare(transform, x),
                  environment=verify_environment(transform, x[0], ref.astype(np.float32)))
    print('MLP verified', digest, 'top8', ids, flush=True)
    with cr.donor_files([root/cr.BACKBONE]) as backbone:
        lexicon = cr.Lexicon(root/cr.TOKENIZER, backbone)
        report['meaning'] = meaning11cs.run(lexicon, transform)
        report['embedding_bytes'] = backbone.bytes_read
    return report


def replay(out):
    data = parse_json((out/'report.json').read_bytes())
    x = probes()
    loader = {'r2': co.restore, 'u17d': cq.restore}[data['family']]
    op = loader((out/'expert.vw').read_bytes(), data['expert']['sha256'])
    arrays = [op(x)]
    if data['family'] == 'r2':
        layer = cr.Layer.load(out/'mlp.safetensors', data['layer_sha256'])
        y, route = layer.forward(x, norm_topk_prob=data['norm'])
        if route.indices[0].tolist() != data['top8']:
            raise AssertionError('different route after restart')
        arrays.append(y)
    if [sha256(a.astype('<f4').tobytes()).hexdigest() for a in arrays] != data['outputs']:
        raise AssertionError('different probe outputs, check device, NumPy and BLAS')
    if any(p in sys.modules for p in ('mlx', 'torch', 'transformers', 'mlx_vlm')):
        raise AssertionError('unexpected model runtime')
    return data


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--model-dir', type=Path)
    parser.add_argument('--family', choices=('r2', 'u17d'))
    parser.add_argument('--layer', type=int, default=0)
    parser.add_argument('--expert', type=int, default=0, help='U17D local expert')
    parser.add_argument('--replay', action='store_true')
    args = parser.parse_args()
    if args.replay:
        if args.model_dir or args.family:
            parser.error('replay only needs --out')
        data = replay(args.out)
        print('VWRESULT replay', data['family'], 'native-only', data['outputs'])
        return
    if not args.model_dir or not args.family or args.out.exists():
        parser.error('need family, local model directory and a fresh output directory')
    if args.family == 'r2' and args.expert:
        parser.error('the R2 probe uses the first expert chosen by its own router')
    if args.out.resolve().is_relative_to(args.model_dir.resolve()):
        parser.error('output must be outside source')
    args.out.mkdir(parents=True)
    start = time.perf_counter()
    data = execute(args.family, args.model_dir, args.out, args.layer, args.expert)
    data.update(family=args.family, layer=args.layer, numpy=np.__version__,
                python=sys.version.split()[0], seconds=round(time.perf_counter()-start, 3))
    with (args.out/'report.json').open('x') as f:
        json.dump(data, f, sort_keys=True, allow_nan=False, indent=2)
        f.write('\n')
    print('VWRESULT report', json.dumps(data, sort_keys=True, separators=(',', ':')))


if __name__ == '__main__':
    main()
