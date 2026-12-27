"""Audit an isolated lexical extension, old vocabulary and withdrawal."""
import argparse
from dataclasses import replace
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

import aliases11ef
import associate11ef as ef
import other11ef2
from vibeweights.mutual11ef2 import Bank, Links


GROUPS = {'first': aliases11ef, 'second': other11ef2}
CONTROLS = ('inputs', 'block', 'spelling', 'random', 'shifted')
FIRST_PINS = {
    'block': 'f1cd01a5459b000029dd3b373dc609068c4492d8379c9c5b0483cd9c5d3fde37',
    'inputs': 'c0916388a756bf87d0d4719a6982fe71b60fecee9aa883b5747185c5af6196ca',
    'random': '04872c65ef1a0b5552ab1fd72b9626af19726b9ff7340d700ec0f533a9aab5f6',
    'shifted': 'c445159d718170b042a95a8b4077c9b3f42cdade9f063469becbc12726d3dfe0',
    'spelling': 'c205e09897f6b50e59c94472703664eec2575ee2474d86a9e86896430d2534b7'
}


def names(group):
    terms = tuple(sorted(x for x, _ in group.PAIRS))
    cues = tuple(sorted(tuple(y for _, y in group.PAIRS)+group.UNKNOWN))
    return terms, cues


def measure(table, group, base, rules):
    terms, _ = names(group)
    pos, neg = [], []
    for term, cue in group.PAIRS:
        for alt in terms:
            if alt != term:
                p = table.choose(cue, term, alt)
                pos.append('+' if p == term else '-' if p is None else 'x')
    for cue in group.UNKNOWN:
        neg.extend(table.choose(cue, a, b) is not None for a, b in combinations(terms, 2))
    if len(pos) != 552 or len(neg) != 3312:
        raise ArithmeticError('lexical size')
    words = dict(correct=pos.count('+'), absent=pos.count('-'), wrong=pos.count('x'), false=sum(neg))
    reader = replace(base, model=ef.AliasHead(base.model, table))
    host = ef.exercise(reader, rules, group.PAIRS, group.UNKNOWN)
    test = {k: host[k] for k in ('correct', 'absent', 'wrong', 'false', 'pin', 'events')}
    words['cost'] = ef.cost(words, 552, 3312)
    test['cost'] = ef.cost(test, 96, 48)
    return dict(words=words, test=test)


def positive(root):
    base, rules = ef.recipient(root), ef.du.counts(root)
    units = []
    for group in GROUPS.values():
        terms, cues = names(group)
        mapping = {cue: term for term, cue in group.PAIRS}
        data = bytes(127*int(mapping.get(c) == x) for c in cues for x in terms)
        units.append(Links.distil(ef.Lexicon(terms, cues, data)))
    for group in GROUPS.values():
        check = measure(Bank(tuple(units)), group, base, rules)
        if any(x['cost'] for x in check.values()):
            raise ArithmeticError('positive control did not reach recipient')
    print('VWINFO control', [len(u.pairs) for u in units])


def extract_tables(root, front):
    from extract11ef import extract
    base, rules = ef.recipient(root), ef.du.counts(root)
    receipt = {}
    for key, group in GROUPS.items():
        terms, cues = names(group)
        x, y, trace = extract(front, tuple(sorted(terms+cues)))
        tables = ef.compile_tables(x, y, terms, cues)
        pins = {k: sha256(v.pack()).hexdigest() for k, v in tables.items()}
        if key == 'first' and pins != FIRST_PINS:
            raise ArithmeticError('EF control did not reproduce')
        links = {k: Links.distil(v) for k, v in tables.items()}
        links['both'] = links['inputs'].common(links['block'])
        saved = {}
        for arm, unit in links.items():
            raw = unit.pack()
            with (root/(key+'_'+arm+'.links')).open('xb') as f:
                f.write(raw)
            saved[arm] = sha256(raw).hexdigest()
        # Densities are assessed in isolation. No dense weights leave this process.
        dense = {k: measure(tables[k], group, base, rules) for k in ('inputs', 'block')}
        receipt[key] = dict(trace=trace, pins=pins, saved=saved, dense=dense)
    with (root/'receipt.ef2').open('x') as out:
        json.dump(receipt, out, sort_keys=True, allow_nan=False)


def better(arm, controls):
    for k, decline in [('test', 96*48), ('words', 552*3312)]:
        if arm[k]['cost'] >= min([decline]+[r[k]['cost'] for r in controls]):
            return False
    return True


def study(root, front):
    if front.exists() or any((root/(k+'.ef')).exists() for k in CONTROLS):
        raise ValueError('remove donor and dense projections')
    base, rules = ef.recipient(root), ef.du.counts(root)
    receipt = json.loads((root/'receipt.ef2').read_bytes())
    arms = {}
    for arm in (*CONTROLS, 'both'):
        def load(key):
            return Links.load(root/(key+'_'+arm+'.links'), receipt[key]['saved'][arm])
        first, second = load('first'), load('second')
        original = measure(Bank((first,)), aliases11ef, base, rules)
        joined = Bank((first, second))
        old = measure(joined, aliases11ef, base, rules)
        new = measure(joined, other11ef2, base, rules)
        restored = measure(Bank((load('first'),)), aliases11ef, base, rules)
        if original != old or old != restored:
            raise ArithmeticError('interference after extension or withdrawal')
        arms[arm] = dict(first=old, second=new, retained=True, restored=True,
                         links=[len(u.pairs) for u in joined.units],
                         sizes=[len(u.pack()) for u in joined.units],
                         replay=ef.du.lab.digest((original, old, restored)))
    fresh = {k: a['second'] for k, a in arms.items()}
    controls = [fresh[k] for k in ('spelling', 'random', 'shifted')]
    controls.append(receipt['second']['dense']['inputs'])
    input_gain = better(fresh['inputs'], controls)

    def gain(arm):
        return (better(fresh[arm], controls+[fresh['inputs']])
                and all(fresh[arm][k][m] <= fresh['inputs'][k][m]
                        for k in ('words', 'test') for m in ('false', 'wrong')))
    return dict(schema='vw-ef2-1', published=0, donor_removed=True,
                receipt=receipt, arms=arms, inputs_gain=input_gain,
                block_gain=gain('block'), both_gain=gain('both'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('check', 'extract', 'run', 'replay'))
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--front', required=True, type=Path)
    args = parser.parse_args()
    if args.stage == 'check':
        positive(args.out)
    elif args.stage == 'extract':
        extract_tables(args.out, args.front)
    else:
        ef.du.lab.emit(args.out/'mutual.json', study(args.out, args.front), args.stage == 'replay')
