"""Audit one archived behavior and optional new traces, never activate a candidate."""
import argparse
from base64 import b64encode
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import random

import numpy as np

from vibeweights.bridge11ci import consensus, digest, pack, prompts, read_trace
from vibeweights.implication11ch import Head, from_sensor, infer

ARCHIVE = '4c285cc3df5de8a351605578fec07ee2d7230ac912eeef63d1d7752a501bf5cf'
REPLY = 'cd6a58592a250effbd43287345e11716a138dd1281c3e700b93e0110c7998543'
# A short reproducibility fixture. The rest of the text is not an additional observation.
SENTENCE = 'The fan is off, so the sensor did not overheats.'
FORMS = ('antecedent_false', 'antecedent_true', 'consequent_false', 'consequent_true')


def archive(path=None):
    if path is None:
        return from_sensor(SENTENCE)
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != ARCHIVE:
        raise ValueError('unrecognized source archive')
    row = json.loads(raw)['ood_unscripted_8']['rows']['OOD2_Contrapositive']
    if row['sr'] != 'eos' or sha256(row['text'].encode()).hexdigest() != REPLY:
        raise ValueError('different completion')
    tail = row['text'].rsplit('. ', 1)[-1]
    if tail != SENTENCE:
        raise ValueError('fixture no longer faithful to source')
    return from_sensor(tail)


class Table:
    def __init__(self, votes):
        self.table = dict(zip(((False, False), (False, True), (True, False), (True, True)),
                              votes, strict=True))

    def step(self, reverse, matches):
        return self.table[reverse, matches]


def oracle(edges, facts, query):
    """Enumerate possible worlds. No inference routines or prompt template involved."""
    names = {abs(x) for pair in edges for x in pair} | set(map(abs, facts)) | {abs(query)}
    numbers = np.arange(2 ** len(names))
    truth = {key: (numbers & (1 << i)) != 0 for i, key in enumerate(sorted(names))}

    def value(x):
        return truth[x] if x > 0 else ~truth[-x]

    keep = np.ones(len(numbers), dtype=bool)
    for x in facts:
        keep &= value(x)
    for left, right in edges:
        keep &= ~value(left) | value(right)
    allowed = value(query)[keep]
    if not len(allowed):
        raise ValueError('inconsistent exam')
    return 1 if allowed.all() else -1 if not allowed.any() else 0


def exam():
    rng = random.Random(183072)
    for length in (1, 2, 4, 8):
        for i, name in enumerate(FORMS):
            for _ in range(32):
                signed = [x * rng.choice((-1, 1)) for x in rng.sample(range(100, 100000), length+3)]
                path, extra = signed[:-2], signed[-2:]
                edges = [*zip(path, path[1:]), tuple(extra)]
                rng.shuffle(edges)
                src, dst = (path[0], path[-1]) if i < 2 else (path[-1], path[0])
                facts = [src if i % 2 else -src, extra[0]]
                rng.shuffle(facts)
                yield length, name, edges, facts, dst, oracle(edges, facts, dst)


def check_exam(cases):
    expected = {(n, name): 32 for n in (1, 2, 4, 8) for name in FORMS}
    if (Counter((n, name) for n, name, *_ in cases) != expected or
            len({digest([e, f, q]) for _, _, e, f, q, _ in cases}) != 512):
        raise ValueError('incomplete or repeated exam')
    for n, name, edges, facts, query, gold in cases:
        if len(edges) != n+1 or gold != (0, 1, -1, 0)[FORMS.index(name)]:
            raise ValueError('inconsistent exam key')


def measure(head, cases):
    check_exam(cases)
    totals = Counter()
    details = {}
    for length, form, edges, facts, query, gold in cases:
        row = details.setdefault(str(length), {}).setdefault(form, Counter())
        r = infer(head, edges, facts, query)
        if r.conflict:
            outcome = 'conflict'
        elif r.value is None:
            outcome = 'missed' if gold else 'withheld'
        else:
            outcome = 'correct' if gold == r.value else 'wrong'
        for bucket in (totals, row):
            bucket['cases'] += 1
            bucket[outcome] += 1
            bucket['missing_support'] += int(bool(r.missing))
    return dict(totals=dict(totals), details=details)


def evaluate_trace(trace, cases):
    labels, stats = consensus(trace)
    candidate = Head.from_votes(labels)
    result = measure(Head.load(candidate.seal()), cases)
    totals = result['totals']
    # A non-answer in the exam is not by itself proof of a correct UNKNOWN vote.
    gold = [oracle([(1, 2)], [x], 2 if abs(x) == 1 else 1) for x in (-1, 1, -2, 2)]
    passed = (labels == gold and totals['cases'] == 512 and
              totals.get('correct') == 256 and totals.get('withheld') == 256)
    return dict(provenance_verified=False, fingerprint=trace['fingerprint'], trace_sha256=trace['sha256'],
                votes=labels, quality=stats, result=result, passed=passed), candidate


def run(source=None, trace=None):
    sensor = archive(source)
    cases = list(exam())
    local = [0, 1, -1, 0]
    observed = [sensor.step(i >= 2, bool(i % 2)) for i in range(4)]
    wrong = [None, None, 1, None]
    controls = {
        'empty': Head.from_votes([None]*4), 'inverted': Head.from_votes(wrong),
        'local': Head.from_votes(local), 'table': Table(observed),
        'archived': Head.load(sensor.seal())}
    results = {k: measure(h, cases) for k, h in controls.items()}
    t = results['archived']['totals']
    reverse = sum(row['consequent_false'].get('correct', 0)
                  for row in results['archived']['details'].values())
    partial = (reverse >= .95*128 and not t.get('wrong') and
               not t.get('conflict') and results['archived'] == results['table'])
    complete = [('UNKNOWN', 'eos'), ('YES', 'eos'), ('NO', 'eos'), ('UNKNOWN', 'eos')]*4
    invalid = complete.copy()
    invalid[2] = ('NO', 'max_tokens')
    fixtures = dict(perfect=complete, incomplete=invalid,
                    inverted=[('YES' if x == 'NO' else x, s) for x, s in complete])
    simulated = {k: evaluate_trace(pack(digest(k), v), cases)[0] for k, v in fixtures.items()}
    report = dict(input_mode='verified_archive' if source else 'sentence_fixture',
                  source_sha256=ARCHIVE, response_sha256=REPLY, first_only=observed,
                  observed_packet=b64encode(sensor.seal()).decode(), exam_sha256=digest(cases),
                  prompt_digest=digest(prompts()), controls=results, partial_passed=partial,
                  synthetic_protocol_controls=simulated, supplied_trace=None)
    accepted = None
    if trace is not None:
        result, candidate = evaluate_trace(trace, cases)
        report['supplied_trace'] = result
        if result['passed']:
            accepted = candidate.seal()
            report['candidate_sha256'] = sha256(accepted).hexdigest()
    return report, accepted


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path, help='optional original, SHA256 pinned')
    parser.add_argument('--trace', type=Path, help='optional output of cale11ci.py')
    parser.add_argument('--out', type=Path, required=True, help='new directory')
    args = parser.parse_args()
    if args.out.exists():
        parser.error('output already exists')
    trace = read_trace(args.trace) if args.trace else None
    result, candidate = run(args.archive, trace)
    args.out.mkdir(parents=True)
    if candidate is not None:
        with (args.out/'candidate.ch').open('xb') as f:
            f.write(candidate)
    with (args.out/'bridge.json').open('x', encoding='utf-8') as f:
        json.dump(result, f, sort_keys=True, allow_nan=False, separators=(',', ':'))
        f.write('\n')
    print('archived', result['controls']['archived']['totals'])
    print('supplied trace (provenance unverified)', 'not supplied' if trace is None else 'passed' if candidate else 'rejected')


if __name__ == '__main__':
    main()
