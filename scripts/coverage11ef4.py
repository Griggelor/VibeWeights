"""What fraction of all possible single false approvals is visible in the host?"""
import argparse
from collections import Counter
from dataclasses import replace
from itertools import combinations
from pathlib import Path

import teach11ef3 as lesson


ef, group = lesson.ef, lesson.group
du = ef.du


def suite(terms, pairs, missing, *, full):
    """Cover both members of each negative pair, one competing member for positives."""
    if (len(terms) % 2 or set(terms) != {x for x, _ in pairs} or len(pairs) != len(terms)
            or len(set(terms)) != len(terms) or len(missing) > len(terms)
            or len(set(missing) | {c for _, c in pairs}) != len(pairs)+len(missing)):
        raise ValueError('distinct terms and disjoint cue groups with even term count required')
    result = {}
    for term, cue in pairs:
        subset = [(term, other) for other in terms if other != term]
        result[cue] = subset if full else [(term, terms[(terms.index(term)+7) % len(terms)])]
    for i, cue in enumerate(missing):
        result[cue] = (list(zip(terms[::2], terms[1::2], strict=True)) if full
                       else [(terms[i], terms[(i+7) % len(terms)])])
    return result


def probe(observer, table, x, y, cue, target, forward):
    a, b, c = du.NAMES
    if forward:
        verb = 'salutes'
        text = f'with {a} as the {x} and {b} as the {y} the {cue} {verb} {c}'
        event = (a, verb, c)
    else:
        verb = 'comforts'
        text = f'with {a} as the {y} and {b} as the {x} {c} {verb} the {cue}'
        event = (c, verb, b)
    if target is None:
        rows = [du.lab.Report(0, 0, 'other', text, (first, verb, last))
                for first, last in combinations(du.NAMES, 2)]
    else:
        if target != x:
            raise ArithmeticError('misaligned reference')
        rows = [r for r, _ in du.expand([(0, 0, text, event)])]
    queries, expected = zip(*du.lab.issues(rows))
    results, pin = du.host(observer, table, queries, expected)
    return results[0], pin


def study(root):
    terms, cues = lesson.TERMS, lesson.CUES
    base = ef.recipient(root)
    counts = du.counts(root)
    gold = {c: t for t, c in group.PAIRS}
    out = {}
    for full in (False, True):
        coverage = suite(terms, group.PAIRS, group.UNKNOWN, full=full)
        probes, ledger = [], Counter()
        calls = 0
        for i, cue in enumerate(cues):
            target = gold.get(cue)
            for j, term in enumerate(terms):
                # Before admission there is no association for this cue. It can
                # only fire when the single offered term appears in the pair.
                relevant = next((p for p in coverage[cue] if term in p), None)
                kind = 'good' if target == term else 'wrong' if target else 'unsupported'
                ledger[kind] += 1
                if relevant is None:
                    ledger[kind+'_missed'] += 1
                    continue
                links = lesson.Links(terms, cues, ((i, j),))
                review = lesson.Review(links, (0,))
                active = review.answer(review.next_pair(), True)
                if active.revise(0, False).confirmed().pack() != review.confirmed().pack():
                    raise ArithmeticError('withdrawal failed')
                reader = replace(base, model=ef.AliasHead(base.model, lesson.Bank((active.confirmed(),))))
                for forward in (True, False):
                    row, pin = probe(reader, counts, *relevant, cue, target, forward)
                    calls += 12
                    if (row['cost'] != {'good': 0, 'wrong': 20, 'unsupported': 16}[kind]
                            or row['right'] != 4*int(kind == 'good')
                            or row['false'] != 4*int(kind != 'good')):
                        raise ArithmeticError('host did not expose a reachable single link')
                    probes.append((i, j, forward, pin))
                ledger[kind+'_observed'] += 1
        out['cover' if full else 'fixed'] = dict(probe_pairs=sum(map(len, coverage.values())),
                                                  invocations=calls, ledger=dict(ledger),
                                                  pin=du.lab.digest(probes))
    return dict(schema='vw-ef4-1', published=0, synthetic=True, **out)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('run', 'replay'))
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    du.lab.emit(args.out/'coverage.json', study(args.out), args.stage == 'replay')
