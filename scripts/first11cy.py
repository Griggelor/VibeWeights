"""Audit a detached R2 prefix and try independent VibeWeights readouts after acceptance."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
import time

import numpy as np

import native_donor11cr as original
import oracle11cy
import relations11cz
from vibeweights import native11cr as cr, front11cy as cy
from vibeweights.context11cy import context
from vibeweights.tensor11cn import SafeTensorSet, parse_json


def relative(y, ref):
    diff = np.linalg.norm(np.asarray(y, float)-ref)
    norm = np.linalg.norm(ref)
    if not np.isfinite(diff) or not np.isfinite(norm):
        raise ArithmeticError('nonfinite comparison')
    return float(diff/max(1e-14, norm))


def digest(x):
    return sha256(x.astype('<f4').tobytes()).hexdigest()


def audit_weights(key, packed, s, b, bits, actual):
    """Independent bit-stream decoder including fields crossing 32-bit boundaries."""
    for start in range(0, len(packed), 128):
        span = slice(start, start+128)
        binary = np.unpackbits(packed[span].astype('<u4', copy=False).view('u1'), axis=-1,
                               bitorder='little')
        fields = binary.reshape(len(binary), -1, bits)
        codes = fields @ (2**np.arange(bits, dtype=np.uint16))
        ref = codes.reshape(*s[span].shape, 64).astype(float)*s[span, :, None]+b[span, :, None]
        if not np.allclose(actual[span], ref.reshape(len(binary), -1), atol=1e-10, rtol=2e-7):
            raise ArithmeticError('affine decoding failed '+key)


def check_moe(front, root, record, idx, pre, result, trace, ref):
    path = root/f'mlp{idx}.safetensors'
    errors = []
    with SafeTensorSet([path], expected={path: record['mlps'][idx]['pin']}) as source:
        for i, vector in enumerate(ref['mlp']):
            y, ids, _ = original.reference_r2(source, idx, vector, True)
            if trace.indices[i].tolist() != ids:
                raise ArithmeticError(f'top-8 disagreement at {idx}/{i}')
            actual = front.mlps[idx].forward(pre['mlp'][0, i], norm_topk_prob=True)[0]
            target = ref['residual'][i]+ref['inject'][i, :, None]*y
            errors.append(max(relative(result[0, i], target), relative(actual, y)))
    if not max(errors) < 1e-4:
        raise ArithmeticError(f'MLP disagreement {errors}')
    return errors


def verify(front, root, record, idx, stream, *, reference=oracle11cy.reference):
    pre, result, trace = front.block(stream[None], idx, augmented=idx == 1)
    ref = reference(stream, front.weights[idx], front.cfg)
    errors = {k: relative(pre[k][0], v) for k, v in ref.items()}
    if not max(errors.values()) < 1e-4:
        raise ArithmeticError(f'context mismatch {errors}')
    moe = check_moe(front, root, record, idx, pre, result, trace, ref)
    return result[0], dict(errors=errors, moe=moe, top8=trace.indices.tolist(), output=digest(result))


def check_context(front, root, record):
    weights = front.weights[0]
    primary = [65, 66]
    x = front.start(primary)
    result, report = verify(front, root, record, 0, x)
    probes = [primary, [66, 65], [65, 65], [66, 66], [65, 67, 66], [66], [65]]
    stages = {}
    for conv, state in ((True, True), (True, False), (False, True), (False, False)):
        outputs = [context(front.start(ids)[None], weights, front.cfg, history=conv,
                           recurrent=state)['mlp'][0] for ids in probes]
        main, reversed_ids, repeated, changed, distractor, alone, start = outputs
        prefix_error = max(relative(y[0], start[0]) for y in (main, repeated, distractor))
        effect = relative(main[1], changed[1])
        if prefix_error >= 1e-4 or (conv and state and effect <= 1e-4):
            raise ArithmeticError('missing or noncausal prefix signal')
        if not conv and not state and max(effect, relative(main[1], alone[0])) >= 1e-4:
            raise ArithmeticError('signal survived reset')
        stages[f'conv{int(conv)}_state{int(state)}'] = dict(
            changed_prefix=effect, prefix_error=prefix_error,
            inserted=relative(distractor[-1], main[-1]), isolated=relative(alone[0], main[1]),
            reversed_suffix=relative(reversed_ids[1], start[0]))
    report.update(probes=probes, stages=stages, readout=digest(front.read(result[None])))
    return report


def select(texts, front, transform, stats, batch_size=12):
    """Batch equal lengths only. Preserve the mixed input order at the readout."""
    groups = {}
    for i, text in enumerate(texts):
        ids = front.tokenize(text)
        groups.setdefault(len(ids), []).append((i, ids))
    matrices = {}
    count = tokens = 0
    for length, values in sorted(groups.items()):
        for start in range(0, len(values), batch_size):
            batch = values[start:start+batch_size]
            ids = [v for i, v in batch]
            rows = [i for i, v in batch]
            x = np.stack([front.start(v) for v in ids])
            outputs = transform(x, ids)
            if matrices and outputs.keys() != matrices.keys():
                raise ArithmeticError('inconsistent readouts')
            for name, states in outputs.items():
                if states.shape != (len(batch), length, 2048) or not np.isfinite(states).all():
                    raise ArithmeticError('invalid readout '+name)
                if name not in matrices:
                    matrices[name] = np.empty((len(texts), 4096), 'f')
                matrices[name][rows] = np.concatenate([states.mean(axis=1), states[:, -1]], axis=1)
            tokens += length*len(rows)
            count += 1
            if count % 8 == 0:
                print('batches', count, 'positions', tokens, flush=True)
    stats.update(tokens=tokens, batches=count, max_length=max(groups),
                 features={k: digest(v) for k, v in matrices.items()})
    return matrices


def study(front):
    stats = dict(routed_macs=0)
    used = set()
    expert = front.mlps[0].branch.detach(253)

    def transform(x, ids):
        pre, full, trace = front.block(x)
        used.update(trace.experts_executed)
        stats['routed_macs'] += int(trace.macs)
        single = expert(pre['mlp'].reshape(-1, 2048))
        return dict(embedding=x[:, :, 0], attention=pre['branch'],
                    skipped=front.read(pre['residual']), single=front.read(cy.inject(pre, single)),
                    complete=front.read(full))

    results = relations11cz.run(lambda texts: select(texts, front, transform, stats))
    stats['distinct_experts'] = len(used)
    results['work'] = stats
    primary = results['features']['complete']
    others = [v for k, v in results['features'].items() if k != 'complete'] + [results['ngrams']]
    results['accepted'] = all(primary['correct'] > v['correct']
                              and primary['unsupported'] <= v['unsupported']
                              and all(primary['by_split'][k] >= v['by_split'][k]
                                      for k in primary['by_split']) for v in others)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument('--model-dir', type=Path)
    modes.add_argument('--replay', action='store_true')
    parser.add_argument('--relations', action='store_true')
    args = parser.parse_args()
    root = args.out
    path = root/'report.json'
    start = time.perf_counter()
    if args.replay:
        report = parse_json(path.read_bytes())
        record = report['record']
        front = cy.Front(root, record)
        if check_context(front, root, record) != report['technical']:
            raise ArithmeticError('restart drift in numerical checks')
        if args.relations != ('relations' in report):
            raise ValueError('replay must cover the original study')
        if args.relations and study(front) != report['relations']:
            raise ArithmeticError('restart drift in language task')
        if any(m in sys.modules for m in ('torch', 'mlx', 'transformers', 'mlx_vlm')):
            raise ArithmeticError('external runtime detected')
        print('VWRESULT replay', sha256(path.read_bytes()).hexdigest(), round(time.perf_counter()-start, 3))
        return
    record = cy.export(args.model_dir, root)
    print('VWINFO exported', record, flush=True)
    front = cy.Front(root, record, audit=audit_weights)
    with cr.donor_files([args.model_dir/cr.BACKBONE]) as original_store:
        lex = cr.Lexicon(args.model_dir/cr.TOKENIZER, original_store)
        for word in ('cold', 'hot', 'If Amy calls Ben', ' Ray will vote'):
            if lex.ids(word) != front.tokenize(word):
                raise ArithmeticError('token IDs changed')
        for idx in {65, 66, 67, *lex.ids('If Amy calls Ben Ray will vote')}:
            target = cr.affine8(original_store, cr.EMBED, 64, idx)
            np.testing.assert_array_equal(front.embeddings([idx])[0], target)
    technical = check_context(front, root, record)
    report = dict(record=record, technical=technical, build_seconds=round(time.perf_counter()-start, 3))
    print('VWINFO verified', technical, flush=True)
    if args.relations:
        tick = time.perf_counter()
        report['relations'] = study(front)
        report['study_seconds'] = round(time.perf_counter()-tick, 3)
    if sys.platform.startswith('linux'):
        import resource
        report['peak_rss_kib_linux'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    raw = json.dumps(report, separators=(',', ':'), allow_nan=False)
    with path.open('xb') as f:
        f.write((raw+'\n').encode())
    print('VWRESULT report', raw)


if __name__ == '__main__':
    main()
