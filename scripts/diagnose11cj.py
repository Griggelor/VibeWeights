"""Blinded single switch fault injection, counterfactual query choice and shadow edit."""
import argparse
from base64 import b64decode
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

import core11cg as lab
from vibeweights import core11cg as cg
from vibeweights.diagnose11cj import counterfactuals, diagnose, shadow
from vibeweights.implication11ch import Head

BRIDGE = lab.ROOT / 'docs/evidence/pt11/bridge11ci/bridge.json'
PACKET = '528d095a2de7a8cc02606bf6480b0315e2704f788eec3ef381e9133df8651867'
SEEDS = (173000, 273000)
ARMS = ('archive', 'random', 'empty', 'inverted', 'direct')
GROUPS = ('intact', 'single', 'double', 'conflicting')
PROBES, CONFIRM, EXAM = 128, 4, 128


def inputs():
    source = lab.reference()[32800]
    kernel = b64decode(json.loads(lab.EVIDENCE.read_bytes())['kernel32800'], validate=True)
    evidence = json.loads(BRIDGE.read_bytes())
    packet = b64decode(evidence['observed_packet'], validate=True)
    if (evidence['input_mode'] != 'verified_archive' or not evidence['partial_passed']
            or sha256(packet).hexdigest() != PACKET):
        raise ValueError('unverified observation')
    return source, kernel, Head.load(packet)


def tasks(rng, n, length):
    return (rng.integers(32, size=n),
            np.stack([rng.choice(32, size=length, replace=False) for _ in range(n)]))


def environments():
    yield 'intact', (), 0
    for i in range(32):
        yield 'single', (i,), i+1
    for i in range(0, 32, 2):
        yield 'double', (i, i+1), None
    yield 'conflicting', (), None


def line(seed, source, kernel, head):
    rng = np.random.default_rng(seed)
    positions, switches = lab.private_world(seed)
    facts = lab.learn_facts(seed, positions, switches)
    recipient = cg.assimilate(facts, kernel, source, lab.EXAMPLE)
    fingerprint = sha256(recipient).hexdigest()
    diagnostic = tasks(rng, PROBES, 13)
    independent = tasks(rng, CONFIRM, 17)
    exam = tasks(rng, EXAM, 23)
    bank = counterfactuals(recipient, source, *diagnostic)
    # Precompute predictions for all shadow copies. Neither independent outcomes nor
    # exam outcomes are accessible to diagnose(). No training occurs here.
    shadows = [shadow(recipient, source, kernel, lab.EXAMPLE, i) for i in range(33)]
    if shadows[0] != recipient:
        raise AssertionError('zero intervention is not identity')

    def predict(batch):
        return np.stack([cg.predict(m, source, *batch)[:, -1] for m in shadows])

    if not np.array_equal(bank, predict(diagnostic)):
        raise AssertionError('simulation disagrees with actual weight edits')
    check, outputs = predict(independent), predict(exam)
    heads = dict(archive=head, random=head, empty=Head.from_votes([None]*4),
                 inverted=Head.from_votes([None, None, 1, None]), direct=None)
    totals = {g: {a: Counter() for a in ARMS} for g in GROUPS}
    example, mistakes = None, []
    for trial, (group, indices, truth) in enumerate(environments()):
        changed = switches.copy()
        changed[list(indices)] ^= 1

        def ends(batch):
            return lab.oracle(positions, changed, *batch)[:, -1]

        outcomes, confirm, target = map(ends, (diagnostic, independent, exam))
        baseline = outputs[0] == target
        for arm, rule in heads.items():
            rand = np.random.default_rng(seed*100+trial) if arm == 'random' else None
            result = diagnose(bank, lambda i: int(outcomes[i]), rule, random=rand)
            if arm == 'archive':
                reference = result
            if arm == 'direct' and reference != result:
                raise AssertionError('direct and archived elimination differ')
            raw = result.survivor
            # One repeated measurement, plus four unseen measurements, only if unique.
            validated = None
            if raw is not None:
                index, first, _ = result.probes[0]
                repeat = int(outcomes[index])
                if group == 'conflicting':
                    repeat = (repeat+1) % 4
                if repeat == first and np.array_equal(check[raw], confirm):
                    validated = raw
            after = outputs[validated or 0] == target
            record = totals[group][arm]
            record.update(episodes=1, unique=int(raw is not None), probes=len(result.probes),
                          checks=(CONFIRM+1)*int(raw is not None), accepted=int(validated is not None),
                          right=int(validated is not None and validated == truth),
                          false=int(validated is not None and validated != truth),
                          false_edit=int(bool(validated) and validated != truth),
                          answers=EXAM, before=int(baseline.sum()), after=int(after.sum()),
                          lost=int((baseline & ~after).sum()), gained=int((after & ~baseline).sum()))
            if arm == 'archive' and group == 'single' and example is None:
                example = dict(flip=indices[0], probes=result.probes, proposed=raw,
                               accepted=validated, before=int(baseline.sum()), after=int(after.sum()))
            if validated is not None and validated != truth:
                mistakes.append([trial, group, arm, indices, raw, result.probes])
    if sha256(recipient).hexdigest() != fingerprint:
        raise AssertionError('mutated recipient')
    return dict(seed=seed, groups=totals, example=example, false_accepts=mistakes)


def summary(rows, start):
    if [r['seed'] for r in rows] != list(range(start, start+10)):
        raise ValueError('missing worlds')
    total = {}
    for g, count in zip(GROUPS, (1, 32, 16, 1)):
        total[g] = {}
        for arm in ARMS:
            acc = Counter()
            for row in rows:
                t = row['groups'][g][arm]
                if (t['episodes'] != count or t['answers'] != count*EXAM
                        or t['before']-t['lost']+t['gained'] != t['after']
                        or t['right']+t['false'] != t['accepted']
                        or not 0 <= t['false_edit'] <= t['false'] <= t['accepted'] <= t['unique'] <= count
                        or not count <= t['probes'] <= 8*count or t['checks'] != 5*t['unique']
                        or not 0 <= t['lost'] <= t['before'] <= t['answers']
                        or not 0 <= t['gained'] <= t['after'] <= t['answers']
                        or t['gained'] > t['answers'] - t['before']
                        or any(type(v) is not int or v < 0 for v in t.values())):
                    raise ValueError('invalid trial counts')
                acc.update(t)
            total[g][arm] = dict(acc)
    tests = total['single']
    active, rand = tests['archive'], tests['random']
    criteria = dict(single=active['right'] >= .95*active['episodes'],
                    intact=total['intact']['archive']['false_edit'] == 0,
                    economy=active['probes'] < rand['probes'] and active['right'] >= rand['right'],
                    stress=all(total[g]['archive']['false'] == 0 for g in GROUPS))
    return dict(criteria=criteria, groups=total, rows=rows)


def run():
    source, kernel, head = inputs()
    results = {}
    for base in SEEDS:
        rows = [line(i, source, kernel, head) for i in range(base, base+10)]
        results[str(base)] = summary(rows, base)
        print(base, results[str(base)]['criteria'], flush=True)
    return dict(kernel_sha256=lab.EXAMPLE, packet_sha256=PACKET, source=source, results=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        parser.error('output already exists')
    data = run()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('x') as out:
        json.dump(data, out, sort_keys=True, separators=(',', ':'), allow_nan=False)
        out.write('\n')


if __name__ == '__main__':
    main()
