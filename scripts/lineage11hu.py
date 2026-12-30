"""Two measured GP2 transfers with a change of roles and shared ancestry."""
from random import Random
import sys

from vibeweights.fused11gm import wire
from vibeweights.lineage11hu import LINKS, ORDERS, ORIGINS, Ledger, Pupil
from vibeweights.specialists11gh import Expert, Team, dot

if __package__:
    from . import frames11ha as ha
else:
    import frames11ha as ha

gp, gh, lab, WORDS = ha.gp, ha.gh, ha.lab, ha.WORDS
STARTS = range(29200, 29296)
ARMS = ('local', 'direct', 'flat', 'double', 'reject_XY', 'reject_YX', 'partial_XY', 'partial_YX')
SOURCES = ORIGINS + ''.join(LINKS)


def roots(state):
    groups = {}
    for source, word, _, _, values in state.deliveries:
        groups.setdefault(source, {})[word] = values
    return tuple(Expert.build(s, s, rows) for s, rows in sorted(groups.items()))


def check(result, excluded=None):
    seen = set()
    for word, sender, parts in result.routes:
        gh.require(sender == parts[0] and excluded not in parts, 'revoked dependency')
        for s in parts:
            gh.require((s, word) not in seen, 'duplicate origin')
            seen.add((s, word))


def row_masks(result):
    # Two four-bit dependency masks per word, followed by relay acceptance bits.
    masks = []
    for sender in LINKS:
        mask = 0
        for word, name, parts in result.routes:
            if name == sender:
                j = WORDS.index(word)
                mask |= 1 << (16+j)
                for source in parts[1:]:
                    mask |= 1 << (4*j + ORIGINS.index(source))
        masks.append(mask)
    return masks


def verify_cuts(ledger, initial, market, archive):
    """Check each cut against the purchases and uncompressed lesson history."""
    heads, changed = [], []
    base = [ledger.compose(ha.FIT, order=o) for o in ORDERS]
    for source in SOURCES:
        removed = ledger.withdraw(source)
        fresh, _ = ha.purchase(initial, market, tuple(k for k in market if k[0] == source))
        relays = []
        for s, batches in archive.items():
            if s != source:
                history = tuple(r for batch in batches for r in batch)
                local = Expert.train(s, s, history)
                counts = tuple(sorted((w, sum(r[0] == w for r in history)) for w in WORDS))
                relays.append(Pupil(local, counts, batches[-1]))
        pupil = ledger.receiver
        own = Team.build('site', (), initial.local).learn(pupil.batch).local
        counts = tuple((w, n + sum(r[0] == w for r in pupil.batch)) for w, n in initial.counts)
        rebuilt = Ledger(Pupil(own, counts, pupil.batch), roots(fresh), tuple(relays))
        gh.require(removed == rebuilt, 'residual origin or lost lesson')
        for order, before in zip(ORDERS, base, strict=True):
            actual = removed.compose(ha.FIT, order=order)
            check(actual, source)
            gh.require(actual == rebuilt.compose(ha.FIT, order=order), 'different reconstruction')
            heads.append(actual.head)
            changed.append(int(actual.head != before.head))
    return heads, changed


def trial(seed):
    data = gp.materials(seed)
    slots, original = data[:2]
    change = Random(f'hq-switch-{seed}').choice(WORDS)
    lines, previous, prior = (), None, {}
    archive = {s: [] for s in LINKS}
    own_history = ()
    for t, world in enumerate(('overlap', 'switch')):
        truth = dict(original)
        if t:
            truth[change] = tuple(-x for x in truth[change])
        later = gh.paid(f'hu-later-{seed}-{t}', WORDS, truth, slots, 434 if t else 288, 4)
        current = (slots, truth, *data[2:5], later)
        lines, packets = ha.evolve(seed, current, world, lines)
        market, log = ha.survey(seed, world, packets, t=t)
        states, paid, costs, initial = ha.study(seed, current, 'hq' if t else 'first',
                                              56, (market, log), previous)
        previous = states[1]
        own_history += paid[1]
        gh.require(costs[:3] == [24, 16, 16] and
                   previous.local == Team.build('own', (), data[4]).learn(own_history).local,
                   'unexpected costs or lost prior lessons')
        for j, s in enumerate(LINKS):
            batch = gh.paid(f'hu-{seed}-{s}-{t}', WORDS, truth, slots, 292+12*t+6*j, 6)
            archive[s].append(batch)
            if t:
                local, counts = prior[s].local, prior[s].counts
            else:
                local, counts = ha.gw.empty(s), tuple(sorted((w, 0) for w in WORDS))
            prior[s] = Pupil.teach(local, counts, batch)
        pupil = Pupil(previous.local, previous.counts, paid[1])
        ledger = Ledger(pupil, roots(previous), tuple(prior.values()))
        gh.require(ledger.roots == tuple(lines), 'misaligned purchases')
        results = [ledger.compose(ha.FIT, *arm.split('_')) for arm in ARMS]
        gh.require(results[1].head == ha.select(previous, paid[1], 'selected')[0],
                   'direct arm diverged from HQ')
        gh.require(results[3].head == ledger.compose(ha.FIT, 'double', 'YX').head,
                   'unfiltered order effect')
        heads = [r.head for r in results]
        cuts, effects = verify_cuts(ledger, initial, market, archive)
        overlaps, masks = [], []
        for r in results[-2:]:
            check(r)
            accepted = {(w, s) for w, s, _ in r.routes}
            overlaps.append([len(r.overlaps), sum(len(keys) for _, _, keys in r.overlaps),
                             sum((w, s) in accepted for w, s, _ in r.overlaps)])
            masks.append(row_masks(r))
        # Two disjoint exams. Use the same activity demand in both periods.
        tasks = data[-1]
        if not t:
            pools = {w: iter(slots[w][338:368]) for w in WORDS}
            tasks = tuple((w, gh.pattern(next(pools[w]))) for w, _ in tasks)
        row = [seed, t, WORDS.index(change), costs[3], len(ledger.pack()),
               [len(h.pack()) for h in heads[-2:]], overlaps, masks, effects]
        yield row, truth, tasks, heads, cuts


def summary(rows):
    periods = []
    for t in (0, 1):
        group = [r for r in rows if r[1] == t]
        singles = [[int(x[:6], 16) for x in r[-1]] for r in group]
        triples = [[int(x[6:], 16) for x in r[-1]] for r in group]
        stable = [[x & ~(63 << (6*r[2])) for x in masks] for r, masks in zip(group, singles, strict=True)]
        def totals(values):
            return [sum(x.bit_count() for x in arm) for arm in zip(*values, strict=True)]
        report = dict(singles=totals(singles), triples=totals(triples), stable=totals(stable),
                      max_admin=max(r[4] for r in group), max_head=max(max(r[5]) for r in group),
                      changed=list(map(sum, zip(*(r[8] for r in group), strict=True))))
        for j, order in enumerate(ORDERS):
            indices = (*range(4), 4+j)
            diffs = {ARMS[i]: gh.diff([x[6+j].bit_count()-x[i].bit_count() for x in triples])
                     for i in indices}
            gains = {ARMS[i]: [sum((x[a] & ~x[b]).bit_count() for x in triples)
                               for a, b in ((6+j, i), (i, 6+j))] for i in indices}
            report[order] = dict(diff=diffs, gain_loss=gains,
                                 overlap=list(map(sum, zip(*(r[6][j] for r in group), strict=True))),
                                 passed=all(d > 0 and w > l for d, w, l, *_ in diffs.values()))
        periods.append(report)
    return periods


def run(starts=STARTS):
    gh.validate(starts, STARTS)
    rows, jobs, cuts, plans, expected, goals = [], [], [], [], [], []
    for seed in starts:
        for row, truth, tasks, heads, removed in trial(seed):
            rows.append(row)
            jobs.append(lab.job(heads, tasks))
            cuts.append(lab.job(removed, tasks))
            plans.append([h.solve(tasks) for h in heads])
            expected.append([h.solve(tasks) for h in removed])
            goals.append([int(dot(truth[w], x) < 0) for w, x in tasks])
    answers, replay = lab.restart(jobs)
    after, revoked = lab.restart(cuts)
    gh.require(wire(answers) == wire(plans) and wire(after) == wire(expected), 'changed isolated result')
    for row, goal, answers_ in zip(rows, goals, answers, strict=True):
        row.append(gp.scores(goal, answers_))
    reports = summary(rows)
    return dict(schema='vw-hu-1', arms=ARMS, order=ORDERS, words=WORDS, sources=SOURCES,
                fields=['seed', 'period', 'change', 'purchase_bytes', 'admin_bytes', 'head_bytes',
                        'overlap', 'routes', 'changed_after_cut', 'masks'],
                rows=rows, summary=reports, fit=ha.FIT, replay=replay, revoked=revoked,
                cuts=sum(map(len, after)), passed=all(r[o]['passed'] for r in reports for o in ORDERS))


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('usage: lineage11hu.py')
    print(wire(run()).decode())
