"""Frozen comparison of partial, forced and absent verb bindings."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

from assign11dc import character
from scenes11df import scenes, ambiguous
from vibeweights.open11df import Case, Similarity, infer, BACKGROUND
from vibeweights.exact11de import Exact
from vibeweights.tensor11cn import parse_json


DE_PIN = 'af645d8c41cb7c879ab39caf5dc9947d68b72299cbda9ef9d4283006962095c4'


def summary(pred, gold):
    if len(pred) != len(gold) or not pred:
        raise ValueError('incomplete trial')
    answered = sum(v is not None for v in pred)
    correct = sum(v == y for v, y in zip(pred, gold, strict=True))
    unsupported = sum(v in (0, 1) and v != y for v, y in zip(pred, gold, strict=True))
    missed = sum(y in (0, 1) and v != y for v, y in zip(pred, gold, strict=True))
    return dict(correct=correct, wrong=answered-correct, abstain=len(pred)-answered,
                unsupported=unsupported, missed=missed,
                digest=sha256(bytes(4 if v is None else v for v in pred)).hexdigest())


def quota(results, cases, percent):
    # Rank without labels. At exactly fixed coverage the diagnostic must also
    # resolve class ties; that tie-break is never used in live inference.
    def key(i):
        c = cases[i]
        return sha256(repr((c.rules, sorted(c.facts), c.negative)).encode()).digest()

    order = sorted(range(len(cases)), key=lambda i: (-results[i].confidence, key(i)))
    pred = [None]*len(cases)
    ties = 0
    for i in order[:len(cases)*percent//100]:
        top = [j for j, p in enumerate(results[i].mass[:4]) if results[i].confidence-p <= 1e-12]
        ties += len(top) > 1
        pred[i] = top[int.from_bytes(key(i), 'little') % len(top)]
    return pred, ties


def evaluate(cases, gold, kinds, uncertain, counts, score, mode):
    results = [infer(c, counts, score, mode) for c in cases]
    for c, result in zip(cases, results, strict=True):
        flipped = Case(c.rules, c.facts[::-1], c.negative)
        if infer(flipped, counts, score, mode) != result:
            raise ArithmeticError('order changed result')
    pred = [r.decision for r in results]
    by_type = {}
    for kind in sorted(set(kinds)):
        ix = [i for i, t in enumerate(kinds) if t == kind]
        row = summary([pred[i] for i in ix], [gold[i] for i in ix])
        by_type[kind] = [row[k] for k in ('correct', 'wrong', 'abstain', 'unsupported')]
    diagnostic = [infer(c, counts, score, mode).decision for c in uncertain]
    sizes = {}
    for n in (25, 50, 75, 100):
        fixed, ties = quota(results, cases, n)
        sizes[str(n)] = dict(**summary(fixed, gold), broken_ties=ties)
    return dict(live=summary(pred, gold), quotas=sizes, by_type=by_type,
                ambiguous_answered=sum(x is not None for x in diagnostic),
                ambiguous_definite=sum(x in (0, 1) for x in diagnostic))


def study(model):
    kinds, cases, gold = zip(*scenes())
    probes = tuple(ambiguous())
    if len(set(cases)) != 1024 or len(probes) != 16:
        raise ArithmeticError('unexpected inventory')
    words = sorted({r[1] for c in cases+probes for r in c.rules+c.facts})
    permutation = dict(zip(words, words[1:]+words[:1], strict=True))
    table = character(sorted(set(words) | set(BACKGROUND)))
    direct = Similarity(model.vector)
    rotated = Similarity(lambda w: model.vector(permutation.get(w, w)))
    arms = {}
    for name, score, mode in [('native', direct, 'open'), ('forced', direct, 'forced'),
                              ('identity', None, 'identity'), ('rotated', rotated, 'open'),
                              ('spelling', Similarity(table.__getitem__), 'open')]:
        arms[name] = evaluate(cases, gold, kinds, probes, model.counts, score, mode)
    ref = arms['native']['quotas']['75']
    if any(v['quotas']['75']['abstain'] != 256 for v in arms.values()):
        raise ArithmeticError('coverage mismatch')
    win = all(ref['correct'] > v['quotas']['75']['correct']
              and ref['unsupported'] <= v['quotas']['75']['unsupported']
              for k, v in arms.items() if k != 'native')
    return dict(de=DE_PIN, cases=len(cases), ambiguous=len(probes), arms=arms,
                all_pass=summary([None]*len(gold), gold), wins=win,
                ambiguous_safe=arms['native']['ambiguous_answered'] == 0,
                data=sha256(repr((cases, gold, probes)).encode()).hexdigest(),
                payload=model.payload)


def emit(path, report, replay):
    if any(m in sys.modules for m in ('torch', 'mlx', 'transformers', 'mlx_vlm')):
        raise ArithmeticError('unexpected model runtime')
    data = json.dumps(report, sort_keys=True, allow_nan=False, separators=(',', ':'))
    raw = (data+'\n').encode()
    if replay:
        if path.read_bytes() != raw:
            raise ArithmeticError('restart drift')
        print('VWRESULT replay', sha256(raw).hexdigest())
    else:
        with path.open('xb') as f:
            f.write(raw)
        print('VWRESULT report', data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--replay', action='store_true')
    args = parser.parse_args()
    with Exact(args.out/'relations.safetensors', DE_PIN) as model:
        report = study(model)
    emit(args.out/'matching.json', report, args.replay)


if __name__ == '__main__':
    main()
