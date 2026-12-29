"""Two learned GH exports, one standalone inference module in a clean directory."""
from itertools import combinations
import json
from pathlib import Path
from random import Random
from secrets import token_urlsafe
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from vibeweights import fused11gm as gm
from vibeweights.specialists11gh import Expert, Team, dot, normalized, pin, wire

if __package__:
    from . import specialists11gh as gh
else:
    import specialists11gh as gh

STARTS = range(22000, 22128)
WORLDS = ('aligned', 'shift')
ARMS = ('local', 'first', 'second', 'uniform', 'shuffled', 'fused')
WORDS = gh.WORDS
SOURCES = ('first', 'second')

# This literal worker has no site packages or import path to the project.
WORKER = """
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path.cwd()))
from portable import Head, wire

results = []
for models, items in json.load(sys.stdin):
    tasks = tuple((w, tuple(x)) for w, x in items)
    results.append([Head.restore(text.encode(), expected).solve(tasks) for text, expected in models])
if any(k.startswith('vibeweights') for k in sys.modules):
    raise RuntimeError('unexpected project import')
sys.stdout.buffer.write(wire(results))
"""


def restart(jobs):
    with TemporaryDirectory() as root:
        path = Path(root)
        shutil.copyfile(gm.__file__, path/'portable.py')
        (path/'apply.py').write_text(WORKER)
        raw = subprocess.check_output([sys.executable, '-I', '-S', '-B', '-W', 'error', 'apply.py'],
                                      input=wire(jobs), cwd=root, timeout=60)
    decoded = json.loads(raw)
    gh.require(raw == wire(decoded), 'noncanonical worker output')
    return decoded, pin(raw)


def materials(seed):
    slots = {w: Random(f'gm-order-{seed}-{w}').sample(range(512), 432) for w in WORDS}
    gh.require(all(len(set(row)) == 432 for row in slots.values()), 'shared observations')
    truth = {w: gh.target(seed, w) for w in WORDS}
    ordering = Random(f'gm-scope-{seed}').sample(WORDS, 4)
    scopes = [tuple(sorted(ordering[i:i+3])) for i in range(2)]
    local = [gh.paid(f'gm-own-{seed}-{i}', WORDS, truth, slots, 396+6*i, 6) for i in range(2)]
    single = [(w, gh.pattern(index)) for w in WORDS for index in slots[w][408:414]]
    pool = {w: iter(slots[w][414:]) for w in WORDS}
    combinations_ = [(w, gh.pattern(next(pool[w]))) for _ in range(6)
                     for triple in combinations(WORDS, 3) for w in triple]
    return slots, truth, scopes, local, tuple(single+combinations_)


def train_export(seed, world, data, truth, i, scope):
    if world not in WORLDS or i not in (0, 1):
        raise ValueError('unknown donor')
    donor = dict(truth)
    if world == 'shift':
        changed = Random(f'gm-flip-{seed}-{i}').choice(scope)
        donor[changed] = tuple(-x for x in donor[changed])
    order = Random(f'gm-skills-{seed}-{i}').sample(WORDS, 4)
    members = []
    for j in range(6):
        rules = {}
        for w in WORDS:
            if (order.index(w)-j) % 4 < 2:
                rules[w] = donor[w]
            else:
                rules[w] = gh.pattern(Random(f'gm-other-{seed}-{i}-{j}-{w}').randrange(512))
        lessons = gh.paid(f'gm-train-{seed}-{i}-{j}', WORDS, rules, data, 198*i+32*j, 32)
        members.append(Expert.train(f'line-{j}', f'teacher-{j}', lessons))
    private = gh.paid(f'gm-private-{seed}-{i}', WORDS, donor, data, 198*i+192, 6)
    team = Team.build(token_urlsafe(24), members, Expert.train('home', 'own', private))
    matrix = dict(gm.fuse(team).weights)
    return gm.Head.build({w: matrix[w] for w in scope}).pack()


def import_all(state, offers, *, shift=False, omit=None):
    for source, scope, raw in offers:
        if source == omit:
            continue
        if shift:
            values = dict(gm.Head.restore(raw, pin(raw)).weights)
            swapped = {w: values[scope[j-1]] for j, w in enumerate(scope)}
            raw = gm.Head.build(swapped).pack()
        expected = gm.approval(state, source, source, scope, raw)
        state = gm.install(state, source, source, scope, raw, expected)
    return state


def uniform(team):
    weights = {}
    for w, values in team.local.weights:
        rows = [normalized(values)]
        rows.extend(normalized(v) for _, v, _ in team.routes(w))
        weights[w] = tuple(map(sum, zip(*rows, strict=True)))
    return gm.Head.build(weights)


def checked(team, tasks):
    model = gm.fuse(team)
    gh.require(team.solve(tasks) == model.solve(tasks)
               and all(team.coefficients(w) == v for w, v in model.weights), 'fusion changed answer')
    return model


def checks(current, base, offers, lessons, tasks):
    """Remove whole exports and a nested pair of independent restrictions."""
    raw = current.pack()
    state = Team.restore(raw, pin(raw))
    heads = []
    for source in SOURCES:
        withdrawn = state.remove_source(source)
        fresh = import_all(base, offers, omit=source)
        for block in lessons:
            fresh = fresh.learn(block)
        gh.require(fresh.experts == withdrawn.experts and fresh.local == withdrawn.local
                   and gm.fuse(fresh) == gm.fuse(withdrawn), 'changed other source')
        heads.append(checked(withdrawn, tasks))
    overlap = sorted(set(offers[0][1]).intersection(offers[1][1]))
    a, b = state.experts
    v = dict(a.weights)[overlap[0]]
    j = max(range(len(v)), key=lambda k: abs(v[k]))
    edited = state.remove_weight(a.source, overlap[0], j).remove_role(b.source, overlap[1])
    first, second = dict(a.weights), dict(b.weights)
    first[overlap[0]] = tuple(x if k != j else 0 for k, x in enumerate(v))
    del second[overlap[1]]
    parts = (Expert.build(a.source, a.origin, first), Expert.build(b.source, b.origin, second))
    fresh = Team.build(base.owner, parts, base.local)
    for block in lessons:
        fresh = fresh.learn(block)
    gh.require(fresh.local == edited.local and gm.fuse(fresh) == gm.fuse(edited)
               and all([(e.source, v, t) for e, v, t in fresh.routes(w)] ==
                       [(e.source, v, t) for e, v, t in edited.routes(w)] for w in WORDS),
               'changed nested contribution')
    heads.append(checked(edited, tasks))
    return heads, [*overlap, j]


def prepare(seed, world):
    data, truth, scopes, local, tasks = materials(seed)
    offers = [(s, scopes[i], train_export(seed, world, data, truth, i, scopes[i]))
              for i, s in enumerate(SOURCES)]
    initial = Team.build(token_urlsafe(24), (), Expert.build('local', 'own', dict.fromkeys(WORDS, (0,)*9)))
    current, shuffled = import_all(initial, offers), import_all(initial, offers, shift=True)
    jobs, records = [], []
    for stage, block in enumerate(local):
        current, shuffled = current.learn(block), shuffled.learn(block)
        heads = [gm.fuse(current.local), gm.fuse(current.remove_source('second')),
                 gm.fuse(current.remove_source('first')), uniform(current),
                 gm.fuse(shuffled), checked(current, tasks)]
        sizes = [len(raw) for _, _, raw in offers]+[len(current.pack()), len(heads[-1].pack())]
        jobs.append(heads)
        records.append([seed, world, stage+1, sizes])
    after, key = checks(current, initial, offers, local, tasks)
    return jobs, records, tasks, after, key


def job(models, tasks):
    raw = [m.pack() for m in models]
    return [(v.decode(), pin(v)) for v in raw], tasks


def evaluate(goals, plans):
    singles, triples = [], []
    for panel in plans:
        ok = [a == b for a, b in zip(goals, panel, strict=True)]
        singles.append(gh.mask(ok[:24]))
        triples.append(gh.mask(all(ok[j:j+3]) for j in range(24, 96, 3)))
    return [[format(n, '06x') for n in group] for group in (singles, triples)]


def summary(rows):
    results = {}
    for world in WORLDS:
        group = [r for r in rows if r[1:3] == [world, 2]]
        single, triple = [[[int(s, 16).bit_count() for s in r[i]] for r in group] for i in (4, 5)]
        diffs = {a: gh.diff([v[-1]-v[j] for v in triple]) for j, a in enumerate(ARMS[:-1])}
        parts = list(map(sum, zip(*single, strict=True)))
        results[world] = dict(diffs=diffs, singles=parts, triples=list(map(sum, zip(*triple, strict=True))),
                              passed=parts[-1] >= parts[0] and all(d > 0 and w > l for d, w, l, *_ in diffs.values()))
    return results


def run(starts=STARTS):
    gh.validate(starts, STARTS)
    rows, jobs, plans, checks, keys, expected = [], [], [], [], [], []
    for seed in starts:
        for world in WORLDS:
            stages, records, tasks, gone, key = prepare(seed, world)
            for heads in stages:
                jobs.append(job(heads, tasks))
                plans.append([list(h.solve(tasks)) for h in heads])
            rows.extend(records)
            checks.append(job(gone, tasks))
            expected.append([list(h.solve(tasks)) for h in gone])
            keys.append(key)
    outputs, digest = restart(jobs)
    chosen, separate = restart([([heads[-1]], tasks) for heads, tasks in jobs])
    post, withdrawal = restart(checks)
    gh.require(wire(outputs) == wire(plans) and wire(post) == wire(expected)
               and wire(chosen) == wire([[v[-1]] for v in plans]),
               'standalone application mismatch')
    for row, (_, tasks), answers in zip(rows, jobs, outputs, strict=True):
        truth = {w: gh.target(row[0], w) for w in WORDS}
        goals = [int(dot(truth[w], x) < 0) for w, x in tasks]
        row.extend(evaluate(goals, answers))
    results = summary(rows)
    return dict(schema='vw-gm-1', arms=ARMS, fields=['seed', 'world', 'stage', 'bytes', 'single', 'triple'],
                cost=dict(each_donor=792, local_step=24), rows=rows, nested=keys, summary=results,
                replay=digest, isolated=separate, withdrawal=withdrawal,
                passed=all(v['passed'] for v in results.values()))


if __name__ == '__main__':
    if sys.argv[1:]:
        raise SystemExit('usage: fused11gm.py')
    print(wire(run()).decode())
