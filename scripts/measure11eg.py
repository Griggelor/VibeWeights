"""Audit disjoint teaching budgets on native R2 proposals after donor removal."""
import argparse
from dataclasses import replace
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import random
from time import perf_counter

import coverage11ef4 as cover
from vibeweights.budget11eg import teach
from vibeweights.inquiry11ef3 import Review, propose
from vibeweights.mutual11ef2 import Bank, Links
from vibeweights.tensor11cn import parse_json


du, ef = cover.du, cover.ef
HERE = Path(__file__).parent
BUDGETS = dict(bits=15, calls=8)
PRIMARY = ('both', 'inputs', 'free', 'spelling', 'both_correct')
BINARY = ('inputs', 'block', 'both', 'random', 'spelling', 'shifted')
ARMS = BINARY+('free', 'both_correct', 'inputs_correct', 'spelling_correct')


def timing(stage, start, **fields):
    import resource
    print('VWINFO timing', json.dumps(dict(stage=stage, seconds=round(perf_counter()-start, 6),
          rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, **fields), sort_keys=True))


def vocab():
    books = parse_json((HERE/'vocab11eg.json').read_bytes())
    if set(books) != {'people', 'objects', 'places'}:
        raise ValueError('incomplete inventory')
    result = {}
    seen = set()
    for name, book in books.items():
        terms, cues = tuple(book['terms']), tuple(book['cues'])
        if len(terms) != 16 or len(cues) != 24 or seen.intersection(terms+cues):
            raise ValueError('invalid or overlapping group')
        seen.update(terms+cues)
        result[name] = terms, cues
    return result


def selection(x, y, terms, cues):
    tables = ef.compile_tables(x, y, terms, cues)
    plans = {k: propose((t,), 16) for k, t in tables.items()}
    plans['both'] = propose((tables['inputs'], tables['block']), 16)
    return plans


def prepare(root, front):
    from extract11ef import extract
    result = {}
    for name, (terms, cues) in vocab().items():
        start = perf_counter()
        x, y, trace = extract(front, tuple(sorted(terms+cues)))
        timing(name+'_native', start, tokens=trace['tokens'])
        start = perf_counter()
        plans = selection(x, y, terms, cues)
        if set(plans) != set(BINARY):
            raise ArithmeticError('incomplete offers')
        record = {}
        for arm, plan in plans.items():
            raw = plan.offers.pack()
            with (root/f'{name}_{arm}.offer').open('xb') as f:
                f.write(raw)
            record[arm] = dict(pin=sha256(raw).hexdigest(), order=plan.order)
        result[name] = dict(plans=record, trace=trace)
        timing(name+'_plans', start)
    with (root/'receipt.eg').open('x') as out:
        json.dump(result, out, sort_keys=True, allow_nan=False)


def votes(name, terms, cues):
    def load(letter):
        rows = parse_json((HERE/f'judge_{letter}11eg.json').read_bytes())[name]
        assigned = [x for x in rows.values() if x is not None]
        if (set(rows) != set(cues) or not set(assigned).issubset(terms)
                or len(assigned) != len(set(assigned))):
            raise ValueError('invalid teaching table')
        inverse = {term: cue for cue, term in rows.items() if term is not None}

        def reply(term, cue):
            return inverse.get(term) if cue is None else rows[cue] == term
        return reply
    return load('a'), load('b')


def train(root, front):
    if front.exists():
        raise ValueError('donor is still present')
    receipt = parse_json((root/'receipt.eg').read_bytes())
    output = {}
    start = perf_counter()
    for name, (terms, cues) in vocab().items():
        record = receipt[name]
        teachers = votes(name, terms, cues)
        plans = {}
        for arm in BINARY:
            info = record['plans'][arm]
            unit = Links.load(root/f'{name}_{arm}.offer', info['pin'])
            if (unit.terms, unit.cues) != (terms, cues) or len(unit.pairs) != 16:
                raise ValueError('plan mismatch')
            plans[arm] = Review(unit, tuple(info['order']))
        # Free questions name only a term, in alphabetical order.
        plans['free'] = Review(Links(terms, cues, tuple((i, i) for i in range(16))), tuple(range(16)))
        output[name] = dict(trace=record['trace'], results={})
        for limit, budget in BUDGETS.items():
            results = {}
            for arm in ARMS:
                mode = 'free' if arm == 'free' else 'correct' if arm.endswith('_correct') else 'binary'
                plan = plans[arm.split('_')[0]]
                result = teach(plan, teachers, budget, limit=limit, mode=mode)
                raw = result.unit.pack()
                with (root/f'{name}_{limit}_{arm}.links').open('xb') as f:
                    f.write(raw)
                results[arm] = [result.questions, result.answer_bits, result.prompt_bits,
                                result.accepted, result.corrected, result.disputed, len(raw),
                                sha256(raw).hexdigest()]
            output[name]['results'][limit] = results
    with (root/'lessons.eg').open('x') as f:
        json.dump(output, f, sort_keys=True, allow_nan=False)
    timing('teach_and_write', start)
    for name in output:
        for arm in BINARY:
            (root/f'{name}_{arm}.offer').unlink()
    (root/'receipt.eg').unlink()


def full_host(base, table, unit, group):
    reader = replace(base, model=ef.AliasHead(base.model, Bank((unit,))))
    suite = cover.suite(unit.terms, group.PAIRS, group.UNKNOWN, full=True)
    truth = {c: t for t, c in group.PAIRS}
    pins = []
    hits = errors = 0
    for cue, pool in suite.items():
        for i, (x, y) in enumerate(pool):
            row, digest = cover.probe(reader, table, x, y, cue, truth.get(cue), i % 2 == 0)
            hits += row['right']
            errors += row['false']+row['wrong']
            pins.append(digest)
    if len(pins) != 304 or errors or hits != 60*len(unit.pairs):
        raise ArithmeticError('host coverage or integrity failure')
    return [hits, errors, du.lab.digest(pins)]


def score(unit, group):
    ok = wrong = false = 0
    for term, cue in group.PAIRS:
        for other in unit.terms:
            if other != term:
                value = unit.choose(cue, term, other)
                ok += value == term
                wrong += value is not None and value != term
    for cue in group.UNKNOWN:
        false += sum(unit.choose(cue, x, y) is not None for x, y in combinations(unit.terms, 2))
    if ok != 15*len(unit.pairs) or wrong or false:
        raise ArithmeticError('incorrect learning or missed activation')
    return [ok, wrong, false]


def study(root, front):
    if front.exists() or list(root.glob('*.offer')) or (root/'receipt.eg').exists():
        raise ValueError('donor or question state retained')
    import people11eg
    import objects11eg
    import places11eg
    groups = dict(people=people11eg, objects=objects11eg, places=places11eg)
    logs = parse_json((root/'lessons.eg').read_bytes())
    base, table = ef.recipient(root), du.counts(root)
    result = {}
    for name, (terms, cues) in vocab().items():
        group = groups[name]
        if (tuple(sorted(x for x, _ in group.PAIRS)) != terms or
                tuple(sorted(tuple(y for _, y in group.PAIRS)+group.UNKNOWN)) != cues):
            raise ValueError('incorrect label inventory')
        record = logs[name]
        trace = record['trace']
        out = {}
        for limit, budget in BUDGETS.items():
            out[limit] = {}
            for arm in ARMS:
                row = record['results'][limit][arm]
                q, bits, prompt, yes, fixed, disagreement, size, pin = row
                unit = Links.load(root/f'{name}_{limit}_{arm}.links', pin)
                if ((unit.terms, unit.cues) != (terms, cues) or len(unit.pack()) != size
                        or (bits if limit == 'bits' else q) > budget or len(unit.pairs) != yes+fixed):
                    raise ArithmeticError('plan, size or budget mismatch')
                host = full_host(base, table, unit, group) if arm in PRIMARY and limit == 'bits' else None
                out[limit][arm] = row[:7]+score(unit, group)+[host]
        random_direct = [sum(w not in group.UNKNOWN for w in random.Random(seed).sample(cues, 8))
                         for seed in range(64)]
        result[name] = dict(trace=trace, arms=out, direct_total=sum(random_direct),
                            direct_range=[min(random_direct), max(random_direct)],
                            pin=du.lab.digest(record['results']))
    def wins(limit, rival):
        pairs = [(r['arms'][limit]['both'][7], r['arms'][limit][rival][7]) for r in result.values()]
        return sum(a > b for a, b in pairs) >= 2 and sum(a-b for a, b in pairs) > 0
    gains = {k: all(wins(k, r) for r in ('free', 'spelling', 'inputs')) for k in BUDGETS}
    return dict(schema='vw-eg-1', published=0, donor_removed=True, groups=result,
                gains=gains, host_invocations=len(PRIMARY)*304*12*len(result),
                columns='queries answer_bits prompt_bits approved supplied disputed bytes correct wrong false host')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('extract', 'teach', 'run', 'replay'))
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--front', required=True, type=Path)
    args = parser.parse_args()
    if args.stage == 'extract':
        prepare(args.out, args.front)
    elif args.stage == 'teach':
        train(args.out, args.front)
    else:
        start = perf_counter()
        du.lab.emit(args.out/'budget.json', study(args.out, args.front), args.stage == 'replay')
        timing(args.stage, start)
