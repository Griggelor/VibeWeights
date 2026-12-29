"""Paired GE lab. All choices, including withdrawals, close before the exam."""
import json
from pathlib import Path
from random import Random
from secrets import token_urlsafe
import sys

from vibeweights import local11gd as gd, partial11fz as fz, transfer11ge as ge
from vibeweights.assess11fa import encode, pin
from vibeweights.meaning11ft import ACTIONS, fit

if __package__:
    from . import partial11fz as lab
else:
    import partial11fz as lab

ft = lab.ft
ROOT = Path(__file__).resolve().parents[1] / 'docs/evidence/pt11/choice11gc'
GD_PIN = '7c19943664d0bc19000d203613b0b1ef9519e3ca2e082cf43857b9c057ef390c'
STARTS = range(14001, 14033)
ARMS = gd.ARMS + ('full', 'random', 'swapped', 'selected')
WORDS = gd.WORDS
HINTS = [gd.TIMES[1-j//2] + ' ' + w for j, w in enumerate(WORDS)] * 4
ORIGINS = ('A', 'B')


def reference():
    data = (ROOT / 'local11gd.json').read_bytes()
    model = (ROOT / 'model11gd.json').read_bytes()
    ft.require(pin(data) == GD_PIN, 'unconfirmed GD reference')
    report = json.loads(data)
    final = {arm: sum(r[3][i][0] for r in report['rows'] if r[2] == 24)
             for i, arm in enumerate(gd.ARMS)}
    ft.require(report['schema'] == 'vw-gd-1' and tuple(report['arms']) == gd.ARMS
               and report['model'] == pin(model) and report['final'] == final
               and len(report['rows']) == 384, 'inconsistent GD reference')
    best = max(('table', *gd.ARMS), key=final.get)
    return json.loads(model), best, pin(data)


def preferences(seed, source, conflicts):
    rng = Random(f'ge-prior-{seed}')
    own = [rng.randrange(2) for _ in WORDS]
    if source is not None:
        order = Random(f'ge-shift-{source}-{seed}').sample(range(4), 4)
        for j in order[:conflicts]:
            own[j] ^= 1
    return own


def scenes(seed, stage, source=None, conflicts=0):
    # Source, local and exam streams never change one another's random draws.
    rng = Random(f'ge-draws-{stage}-{seed}')
    prior = preferences(seed, source, conflicts)
    exam = stage == 'exam'
    items = ft.EXAM if exam else ft.TRAIN if source else ft.TRAIN[4*stage:4*stage+4]
    for anchor in ft.ANCHORS:
        for i, item in enumerate(items):
            j = i % 4
            hint = HINTS[j] if exam else WORDS[j] + ' ' + gd.TIMES[j//2]
            yield (anchor, item, hint, prior[j] ^ (rng.randrange(8) == 0),
                   tuple(rng.randrange(4) != 0 for _ in ACTIONS))


def roles(seed):
    return dict(zip(ft.ANCHORS, ft.fh.TERMS[::-1] if seed % 2 else ft.fh.TERMS, strict=True))


def lessons(host, seed, stage, source=None, conflicts=0):
    school = ft.bind(host, ['ge', seed, stage, conflicts])
    rng = Random(f'ge-order-{stage}-{seed}')
    role = roles(seed)
    records, cost = [], 0
    for case in scenes(seed, stage, source, conflicts):
        choice = rng.choice(ACTIONS)
        outcome, _, _, charge = lab.apply_one(school, case, role[case[0]], choice, False)
        records.append((case[2], choice, outcome))
        cost += charge
    ft.require(cost == (64 if source else 16), 'incomplete paid lessons')
    return tuple(records)


def scores(records, model):
    # The unseen counterpart time is fixed for each activity in the FZ design.
    estimates = [gd.scores(records, h, model) for h in HINTS[:4]]
    return {arm: fz.rows({w: estimates[j][arm] for j, w in enumerate(WORDS)}) for arm in gd.ARMS}


def basis(local, best, stage):
    if best != 'word':
        return local[best]
    # The raw FT score sums one activity and the other time's two activities.
    return tuple((w, round(2*gd.UNIT*v / (6*(stage+1)))) for w, v in local[best])


def admit(owner, local, supplied, skip=None, swapped=False):
    receiver = ge.Receiver(owner, local)
    for source in ORIGINS:
        words = tuple(w for s, w in supplied if s == source and (s, w) != skip)
        values = [supplied[source, w] for w in words]
        raw = ge.wire(dict(zip(words, values[::-1] if swapped else values, strict=True)), words)
        stamp = receiver.approve('receive', source, words, raw.hex())
        receiver = receiver.receive(source, words, raw, stamp)
    return receiver


def advance(receiver, state, block):
    return receiver.advance(state, block, receiver.approve('advance', state, block))


def intervention(local, supplied, scales):
    scores = dict(local)
    for (source, word), scale in zip(supplied, scales, strict=True):
        scores[word] += supplied[source, word] * ge.HALF * scale
    return fz.Receiver(fz.rows(scores)).head()


def check_withdrawal(receiver, supplied, bases, blocks):
    """Refit each counterfactual from the start, excluding exactly one entry."""
    raw = receiver.pack()
    saved = ge.Receiver.restore(raw, pin(raw))
    counters = [0, 0, 0]
    heads = []
    for key in supplied:
        opposite = ('B' if key[0] == 'A' else 'A', key[1])
        if key in saved.retired:
            actual = saved
            counters[0] += 1
        else:
            actual = saved.withdraw(*key)
            counters[1] += 1
            counters[2] += int(opposite not in saved.retired)
        replay = admit(saved.owner, bases[0], supplied, skip=key)
        for local, block in zip(bases[1:], blocks[1:], strict=True):
            replay = advance(replay, local, block)
        # Provenance and the deliberate tombstone differ. Every live bit must match.
        ft.require(actual.entries == replay.entries and actual.local == replay.local
                   and actual.retired == tuple(sorted((*replay.retired, key)))
                   and actual.head() == replay.head(), 'lost independent update')
        heads.append(actual.head().decode())
    return counters, heads


def prepare(seed, conflicts, n, blocks, local, best, donors):
    bases = [basis(available, best, i) for i, available in enumerate(local)]
    keys = fz.request(dict(bases[0]), WORDS, n)
    packets = [ge.wire(donors[s], keys) for s in ORIGINS]
    ft.require(sum(map(len, packets)) == 4*n, 'wrong transfer cost')
    supplied = {(s, word): value for s, p in zip(ORIGINS, packets, strict=True)
                for word, value in zip(keys, ge.decode(p, keys), strict=True)}
    owner = token_urlsafe(24)
    candidate = admit(owner, bases[0], supplied)
    swapped = admit(owner, bases[0], supplied, swapped=True)
    jobs, rows = [], []
    for stage in (1, 2):
        candidate = advance(candidate, bases[stage], blocks[stage])
        swapped = advance(swapped, bases[stage], blocks[stage])
        scales = [candidate.scales().get(key, 0) for key in supplied]
        shuffled = scales.copy()
        Random(f'ge-shuffle-{seed}-{stage}-{n}').shuffle(shuffled)
        heads = [fz.Receiver(local[stage][a]).head() for a in gd.ARMS]
        heads.extend([intervention(bases[stage], supplied, [2]*len(supplied)),
                      intervention(bases[stage], supplied, shuffled),
                      swapped.head(), candidate.head()])
        ft.require(candidate.head() == intervention(bases[stage], supplied, scales),
                   'altered contribution')
        jobs.append(([(head.decode(), pin(head)) for head in heads], HINTS))
        rows.append([seed, conflicts, n*4, (stage+1)*16, b''.join(packets).hex(), scales])
    # A further block has no influence on either exam. Test the live receiver,
    # including contributions already retired autonomously, after this update.
    after = advance(candidate, bases[3], blocks[3])
    counts, removal_heads = check_withdrawal(after, supplied, bases, blocks)
    return jobs, rows, [seed, conflicts, n*4, *counts], removal_heads


def inspect_plan(school, cases, role, plan):
    hits = possible = cost = total = 0
    for j, (case, action) in enumerate(zip(cases, plan, strict=True)):
        anchor, item, hint, hot, truth = case
        ft.observe(school, hint, anchor, item)
        ticket, charge = ft.purchase(school, anchor, item, action, truth)
        cost += charge
        texts, targets = zip(*ft.uses(anchor, item, hot, truth, role[anchor], True))
        outputs = [school.apply(t, ticket) for t in texts]
        result = ft.score(outputs, targets)
        ft.require(len(outputs) == 5 and not result['wrong'] and charge == 2,
                   'invalid application or price')
        total += result['points']
        for k, ((answer, _), target) in enumerate(zip(outputs, targets, strict=True)):
            if target is not None:
                possible |= 1 << (5*j + k)
                if answer == target:
                    hits |= 1 << (5*j + k)
    ft.require(cost == 32 and hits.bit_count() == total, 'incomplete application ledger')
    return hits, possible


def evaluate(host, seed, plans, best, arms=ARMS):
    school = ft.bind(host, ['ge', seed, 'exam'])
    cases = list(scenes(seed, 'exam'))
    ft.require([c[2] for c in cases] == HINTS and len(plans) == len(arms), 'wrong exam')
    actions, masks, targets = '', [], set()
    for plan in plans:
        ft.require(plan == plan[:4]*4, 'inconsistent activity decisions')
        actions += format(sum(ACTIONS.index(a) << i for i, a in enumerate(plan[:4])), 'x')
        hits, possible = inspect_plan(school, cases, roles(seed), plan)
        masks.append(hits)
        targets.add(possible)
    ft.require(len(targets) == 1, 'different exam targets')
    baseline, candidate = masks[arms.index(best)], masks[-1]
    gained, dropped = candidate & ~baseline, baseline & ~candidate
    return [actions, format(possible, '020x'), [format(m, '020x') for m in masks],
            format(gained, '020x'), format(dropped, '020x')]


def summary(rows):
    results = {}
    for conflicts in (1, 3):
        for size in (8, 16):
            for cost in (32, 48):
                subset = [row for row in rows if row[1:4] == [conflicts, size, cost]]
                scores = [[int(h, 16).bit_count() for h in row[8]] for row in subset]
                diffs = {}
                for j, arm in enumerate(ARMS[:-1]):
                    d = [v[-1] - v[j] for v in scores]
                    diffs[arm] = [sum(d), sum(x > 0 for x in d), sum(x < 0 for x in d), min(d), max(d)]
                gains, losses = [sum(int(row[k], 16).bit_count() for row in subset) for k in (9, 10)]
                results[f'{conflicts}-{size}-{cost}'] = dict(
                    right=list(map(sum, zip(*scores, strict=True))), gained=gains, dropped=losses,
                    diffs=diffs, passed=all(d > 0 and w > l for d, w, l, _, _ in diffs.values()))
    return results


def run(starts=STARTS):
    if (type(starts) not in (tuple, list, range) or not starts
            or any(type(s) is not int or s not in STARTS for s in starts)
            or len(set(starts)) != len(starts)):
        raise ValueError('invalid starts')
    model, best, gd_pin = reference()
    hosts = [ft.restore(ft.snapshot(reverse)) for reverse in (False, True)]
    before = [lab.protected(h) for h in hosts]
    jobs, rows, checks, removed = [], [], [], []
    for seed in starts:
        host = hosts[seed % 2]
        blocks = [lessons(host, seed, i) for i in range(4)]
        local = [scores(sum(blocks[:i], ()), model) for i in range(1, 5)]
        for conflicts in (1, 3):
            donors = {s: fit(lessons(host, seed, s, s, conflicts))[0] for s in ORIGINS}
            for n in (2, 4):
                group, records, check, heads = prepare(seed, conflicts, n, blocks, local, best, donors)
                jobs.extend(group)
                rows.extend(records)
                checks.append(check)
                removed.append(([(h, pin(h.encode())) for h in heads], HINTS))
    # No seed, hidden outcomes, source, teaching history or comparison head
    # enters the isolated application of the selected GD + GE parameters.
    choices, digest = lab.restart(jobs)
    isolated, separate = lab.restart([([heads[-1]], hints) for heads, hints in jobs])
    _, post = lab.restart(removed)
    ft.require(isolated == [[plan[-1]] for plan in choices], 'cross-arm dependency')
    for row, plan in zip(rows, choices, strict=True):
        row.extend(evaluate(hosts[row[0] % 2], row[0], plan, best))
    ft.require(before == [lab.protected(h) for h in hosts], 'changed old FH decision')
    result = summary(rows)
    return dict(schema='vw-ge-1', arms=ARMS, basis=best, gd=gd_pin, replay=digest, isolated=separate,
                cost=dict(each_donor=64, exam=32, final_local=64),
                fields=['seed', 'conflicts', 'bytes', 'contacts', 'packets', 'scales', 'choices',
                        'possible', 'hits', 'gained', 'dropped'],
                rows=rows, withdrawal_fields=['seed', 'conflicts', 'bytes', 'retired', 'manual', 'overlap'],
                withdrawals=checks, post=post, summary=result, passed=all(v['passed'] for v in result.values()))


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('usage: transfer11ge.py')
    print(encode(run()).decode())
