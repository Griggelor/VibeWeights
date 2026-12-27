"""Compile two frozen R2 readouts and test lexical transfer after deleting the donor."""
import argparse
from dataclasses import replace
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

import numpy as np

from aliases11ef import PAIRS, UNKNOWN
import route11eb as eb
from vibeweights.alias11ef import AliasHead, Lexicon


TERMS = tuple(sorted(x for x, _ in PAIRS))
CUES = tuple(sorted(tuple(y for _, y in PAIRS)+UNKNOWN))
WORDS = tuple(sorted(TERMS+CUES))
du = eb.du


def compile_tables(inputs, outputs, terms=TERMS, cues=CUES):
    words = tuple(sorted(terms+cues))
    def make(x):
        return Lexicon.from_vectors(terms, cues, x)
    if inputs.shape != outputs.shape or inputs.shape[0] != len(words):
        raise ValueError('incompatible readouts')
    grams = []
    for w in words:
        s = '^'+w+'$'
        grams.append([s[i:i+n] for n in (2, 3) for i in range(len(s)+1-n)])
    keys = sorted(set().union(*grams))
    block = make(outputs)
    matrix = np.frombuffer(block.data, dtype='i1').reshape(len(cues), -1)
    return dict(block=block, inputs=make(inputs),
                shifted=replace(block, data=np.roll(matrix, 1, axis=1).tobytes()),
                spelling=make([[seq.count(g) for g in keys] for seq in grams]),
                random=make(np.random.default_rng(1160).standard_normal(inputs.shape)))


def oracle():
    # For plumbing only. This branch is never the source of a donor table.
    identity = {cue: term for term, cue in PAIRS}
    keys = TERMS+UNKNOWN
    x = [[float(identity.get(w, w) == k) for k in keys] for w in WORDS]
    return Lexicon.from_vectors(TERMS, CUES, x)


def persist(folder, front, replay):
    from extract11ef import extract
    raw, mixed, trace = extract(front, WORDS)
    if raw.shape != (60, 2048) or trace['calls'] != 60 or trace['macs'] <= 0:
        raise ArithmeticError('native readouts required')
    hashes = {}
    for key, table in compile_tables(raw, mixed).items():
        data = table.pack()
        path = folder/(key+'.ef')
        if not replay:
            with path.open('xb') as f:
                f.write(data)
        if path.read_bytes() != data:
            raise ArithmeticError('lexical weights changed')
        hashes[key] = sha256(data).hexdigest()
    info = json.dumps(dict(trace=trace, pins=hashes), sort_keys=True, allow_nan=False).encode()
    if not replay:
        with (folder/'receipt.ef').open('xb') as f:
            f.write(info)
    if (folder/'receipt.ef').read_bytes() != info:
        raise ArithmeticError('changed extraction')
    print('VWINFO extraction', sha256(info).hexdigest(), trace['macs'])


def vocabulary(table):
    outcomes, order, ranks, unknown = [], [], [], []
    for target, cue in PAIRS:
        row = table.row(cue)
        score = row[TERMS.index(target)]
        ranks.append(sum(v >= score for v in row))
        for i, other in enumerate(TERMS):
            if other == target:
                continue
            order.append('+' if score > row[i] else '=' if score == row[i] else 'x')
            chosen = table.choose(cue, target, other)
            outcomes.append('+' if chosen == target else '-' if chosen is None else 'x')
    for cue in UNKNOWN:
        unknown.append(sum(table.choose(cue, x, y) is not None for x, y in combinations(TERMS, 2)))
    return dict(ranks=ranks, top=ranks.count(1), forced=order.count('+'), tied=order.count('='),
                correct=outcomes.count('+'), wrong=outcomes.count('x'), absent=outcomes.count('-'),
                by_unknown=unknown, false=sum(unknown), pin=du.lab.digest((outcomes, order)))


def cost(row, positive, negative):
    # Numerator in units where abstaining on every report costs positive*negative.
    return (5*row['wrong']+row['absent'])*negative + 4*row['false']*positive


def inventory(pairs=PAIRS, unknown=UNKNOWN):
    terms = tuple(sorted(x for x, _ in pairs))
    a, b, c = du.NAMES
    for i, (term, cue) in enumerate(pairs+tuple(zip(terms, unknown))):
        other = terms[(terms.index(term)+7) % len(terms)]
        for x, y in ((term, other), (other, term)):
            start = f'with {a} as the {x} and {b} as the {y} '
            who = a if x == term else b
            for j, (text, event) in enumerate((
                (f'the {cue} salutes {c}', (who, 'salutes', c)),
                (f'{c} comforts the {cue}', (c, 'comforts', who)))):
                yield j, i, start+text, event if i < len(pairs) else None


def recipient(root):
    base = eb.models(root)['learned']
    return replace(base, model=replace(base.model, phrases=True))


def exercise(observer, rules, pairs=PAIRS, unknown=UNKNOWN):
    samples = list(inventory(pairs, unknown))
    if len({s[2] for s in samples}) != 144:
        raise ArithmeticError('duplicate host examples')
    events, reports, paths = [], [], []
    for j, i, text, event in samples:
        frame = du.parse(text, du.NAMES)
        pred, path = observer.model.infer(frame)
        paths.append(path)
        events.append(('+' if pred == event else '-' if pred is None else 'x') if event
                      else ('o' if pred is None else '!'))
        if event:
            reports.extend(r for r, _ in du.expand([(j, i, text, event)]))
        else:
            for a, b in combinations(du.NAMES, 2):
                reports.append(du.lab.Report(j, i, 'other', text, (a, frame.verb, b)))
    queries, target = zip(*du.lab.issues(reports))
    stats, pin = du.host(observer, rules, queries, target)
    row = dict(correct=events.count('+'), wrong=events.count('x'), absent=events.count('-'),
               false=events.count('!'), routes=paths.count('alias'), events=''.join(events),
               queries=len(queries), host=stats[0], pin=pin)
    if (row['host']['right'] != 4*row['correct'] or row['host']['cost'] !=
            4*(5*row['wrong'] + row['absent'] + 4*row['false'])):
        raise ArithmeticError('host did not reproduce role decisions')
    return row


def verify_oracle(root):
    base = recipient(root)
    rules = du.counts(root)
    chosen = exercise(replace(base, model=AliasHead(base.model, oracle())), rules)
    plain = exercise(base, rules)
    if (chosen['correct'] != 96 or chosen['false'] or chosen['routes'] != 96
            or plain['correct'] == 96 and not plain['false']):
        raise ArithmeticError('missing task gap or broken positive control')
    print('VWINFO synthetic', chosen['host'], plain['host'])


def study(root, front):
    if front.exists():
        raise ValueError('remove donor before evaluation')
    receipt = json.loads((root/'receipt.ef').read_bytes())
    if set(receipt['pins']) != {'block', 'inputs', 'shifted', 'spelling', 'random'}:
        raise ValueError('incomplete controls')
    models = {k: Lexicon.load(root/(k+'.ef'), pin) for k, pin in receipt['pins'].items()}
    base = recipient(root)
    rules = du.counts(root)
    models['oracle'] = oracle()
    arms = {'plain': dict(test=exercise(base, rules))}
    for key, table in models.items():
        if table.terms != TERMS or table.cues != CUES:
            raise ValueError('unexpected projection')
        reader = replace(base, model=AliasHead(base.model, table))
        arms[key] = dict(test=exercise(reader, rules), words=vocabulary(table),
                         bytes=len(table.pack()), parameters=len(table.data))
    for arm in arms.values():
        arm['test']['cost'] = cost(arm['test'], 96, 48)
        if 'words' in arm:
            arm['words']['cost'] = cost(arm['words'], 552, 3312)

    def gain(name, controls):
        for k, decline in [('test', 96*48), ('words', 552*3312)]:
            cur = arms[name][k]
            refs = [arms[other][k] for other in controls if k in arms[other]]
            if cur['cost'] >= min([decline]+[r['cost'] for r in refs]):
                return False
            if name == 'block' and any(cur[m] > arms['inputs'][k][m] for m in ['wrong', 'false']):
                return False
        return True
    controls = ['plain', 'spelling', 'shifted', 'random']
    return dict(schema='vw-ef-1', published=0, donor_removed=True,
                **receipt, arms=arms, inputs_gain=gain('inputs', controls),
                block_gain=gain('block', controls+['inputs']), student=eb.PIN,
                inventory=du.lab.digest(list(inventory())))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('check', 'extract', 'confirm', 'run', 'replay'))
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--front', required=True, type=Path)
    args = parser.parse_args()
    if args.stage == 'check':
        verify_oracle(args.out)
    elif args.stage in ('extract', 'confirm'):
        persist(args.out, args.front, args.stage == 'confirm')
    else:
        du.lab.emit(args.out/'aliases.json', study(args.out, args.front), args.stage == 'replay')
