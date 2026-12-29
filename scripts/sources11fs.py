"""Re-run FG on paired source histories and exercise FS journal recovery."""
from contextlib import closing
from dataclasses import astuple
import json
import os
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory

from vibeweights.adapt11fl import Panel
from vibeweights.assess11fa import Case, encode, pin
from vibeweights.reopen11fg import Event, Reliability, Timeline
from vibeweights.sources11fs import Journal, Offer, buy, calibrate

if __package__:
    from . import reopen11fg as fg
else:
    import reopen11fg as fg

SEEDS = range(608, 640)
ARMS = ('value', 'free', 'overall', 'recent', 'conflict', 'first', 'second')
ep = fg.ep


def load(folder):
    spec = json.loads((folder/'input').read_bytes())
    parent = fg.Council.unpack((folder/'base').read_bytes(), spec['pin'])
    case = Case(*spec['case'])
    policy = Reliability(tuple(spec['prior']), tuple((s, tuple(c)) for s,c in spec['sources']))
    return parent, Journal(folder/'log.db', fg.open_case(parent, case), policy)


def probe(folder, crash):
    parent, log = load(folder)
    state = log.read()
    if crash:
        class Interrupted(Journal):
            def connect(self):
                db = super().connect()
                db.create_function('interrupt_now', 0, lambda: os._exit(73))
                db.execute('CREATE TEMP TRIGGER stop BEFORE UPDATE ON head '
                           'BEGIN SELECT interrupt_now(); END')
                return db
        Interrupted(log.path, log.basis, log.policy).append(
            state, Event('first', 'unpaid', 266, False))
        raise ArithmeticError('failed to interrupt')
    c = state.case
    a = log.ask(parent, ep.SCOPE, ep.ROOTS[c.world], c.cue)
    return [state.revision, pin(state.pack()), a.answer, a.reason]


def storage(parent, case):
    # Fixed independent FG test fixture. It never trains the source experiment.
    policy = Reliability((8, 8), (('first', (8, 0, 0, 8)),))
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        raw = parent.pack()
        (folder/'base').write_bytes(raw)
        (folder/'input').write_bytes(encode(dict(pin=pin(raw), case=astuple(case),
            prior=policy.prior, sources=policy.sources)))
        _, log = load(folder)
        reference = log.basis
        current = log.create()
        total = len(reference.pack())
        samples, sessions = [], []

        def restart(crash=False):
            mode = '--crash' if crash else '--open'
            result = subprocess.run([sys.executable, '-B', '-W', 'error', __file__, mode, tmp],
                                    timeout=45, capture_output=True)
            if crash:
                if result.returncode != 73:
                    raise ArithmeticError('wrong interruption')
                return
            result.check_returncode()
            live = json.loads(result.stdout)
            answer = reference.ask(parent, policy, ep.SCOPE, ep.ROOTS[case.world], case.cue)
            if live != [reference.revision, pin(reference.pack()), answer.answer, answer.reason]:
                raise ArithmeticError('restart mismatch')
            sessions.append(live)

        def measure():
            with closing(log.connect()) as db:
                sizes = [db.execute('SELECT coalesce(sum(length(body)),0) FROM '+name).fetchone()[0]
                         for name in ('events', 'checkpoints')]
            samples.append([reference.revision, total, *sizes, log.path.stat().st_size])

        def append(event):
            nonlocal current, reference, total
            current = log.append(current, event)
            reference = reference.advance(reference.revision, event)
            if current.pack() != reference.pack():
                raise ArithmeticError('log divergence')
            total += len(reference.pack())

        restart()
        measure()
        for i in range(1, 256):
            append(Event('first', f'v{i}', 10+i, False))
            if i in (8, 32, 64, 128, 255):
                measure()
        restart()
        restart(True)
        restart()
        with closing(log.connect()) as db:
            if db.execute('SELECT max(rev) FROM events').fetchone() != (255,) or (
                    db.execute('SELECT max(rev) FROM checkpoints').fetchone() != (128,)):
                raise ArithmeticError('uncommitted records')
        append(Event('first', 'release', 266, None, 'v255'))
        measure()
        restart()
        with closing(log.connect()) as db, db:
            db.execute('DELETE FROM checkpoints WHERE rev>0')
        restart()
        if not sessions[0][2] or sessions[1][2:] != [None, 'new-evidence'] or (
                sessions[3][2:] != sessions[0][2:]):
            raise ArithmeticError('wrong release')
        return dict(sizes=samples, sessions=sessions, basis=json.loads(log.basis.pack()),
                    passed=4*sum(samples[-1][2:4]) < total)


def sample(seed, i, correct, weak):
    rng = Random(f'fs-votes-{seed}-{i}')
    shared = rng.random() < .045
    kin = rng.random() < .14
    votes = []
    for j in range(2):
        missing = rng.random() < .10
        wrong = rng.random() < (.32 if weak == j else .06)
        votes.append(None if missing else correct != (shared or wrong))
    if kin and votes[1] is not None:
        votes[1] = votes[0] if votes[0] is not None else votes[1]
    price = rng.choice((1, 2, 4))
    third = None if rng.random() < .13 else correct != (rng.random() < .075)
    return votes, kin, price, third


def observe(parent, c, names, votes, kin):
    graph = dict(fg.SOURCES)
    graph[names[1]] = ('first',) if kin else ()
    timeline = Timeline.open(parent, c, 'original', 'complaint', 10, graph)
    for i, (name, vote) in enumerate(zip(names, votes)):
        if vote is None:
            continue
        try:
            timeline = timeline.advance(timeline.revision, Event(name, f'v{i}', 11+i, vote))
        except ValueError as exc:
            if not (kin and i and votes[0] is not None and str(exc) == 'overlapping witnesses'):
                raise
    live = {e.source:e.agrees for e in timeline.active()}
    if kin and len(live) > 1:
        raise ArithmeticError('overlapping witnesses accepted')
    return tuple(live.get(n) for n in names)


def batch(inputs, names, history):
    offers = [Offer(names, observe(p,c,names,v,k), price) for p,c,v,k,price,*_ in inputs]
    completed = [[(truth, o.visible()) for o,truth,*_ in rows if o.visible()] for rows in history['value']]
    panel = Panel.before(completed, names)
    scores = {}
    for arm in ARMS:
        decisions = []
        purchases = set()
        if arm in history:
            model = calibrate(history[arm], names)
            predictions = [model(o) for o in offers]
            purchases = buy(offers, predictions, arm == 'conflict')
            for i, pred in enumerate(predictions):
                reply = inputs[i][-1] if i in purchases else None
                decisions.append(pred.margin(reply) >= 0)
            history[arm].append([(o, inputs[i][5], inputs[i][6], i in purchases,
                                  inputs[i][-1] if i in purchases else None)
                                 for i,o in enumerate(offers)])
        elif arm == 'free':
            # Same pre-payment posterior as value, with purchase disabled.
            model = calibrate(history['value'][:-1], names)
            decisions = [model(o).margin() >= 0 for o in offers]
        else:
            name = names[0] if arm=='first' else names[1] if arm=='second' else getattr(panel, arm)
            decisions = [dict(o.visible()).get(name, False) for o in offers]
        score = [0, 0, 0, 0, len(purchases), 0]
        for i, active in enumerate(decisions):
            truth, n, reply = inputs[i][5:]
            score[int(not truth) if active else 2] += n
            if i in purchases:
                score[3] += offers[i].price
                score[5] += reply is None
        if score[3] > len(offers):
            raise ArithmeticError('budget exceeded')
        scores[arm] = score
    return scores


def summarize(series):
    totals = {a:[sum(col) for col in zip(*(row[a] for row in series))] for a in ARMS}
    def net(score):
        return score[0] - 4*score[1] - score[3]
    differences = {}
    for arm in ARMS[1:]:
        d = sorted(net(row['value']) - net(row[arm]) for row in series)
        differences[arm] = [sum(d), sum(d[:-2]), sum(x>0 for x in d), sum(x<0 for x in d),
                            min(d), max(d)]
    passed = all(differences[a][j]>0 for a in ARMS[1:5] for j in (0,1))
    return dict(totals=totals, net={k:net(v) for k,v in totals.items()},
                differences=differences, passed=passed)


def examples(seed, weak):
    inputs, cases = [], []
    for g, group in enumerate(fg.fa.TEACHING):
        p, state, _ = fg.fa.history(group, seed)
        raw = p.pack()
        for j, profile in enumerate(fg.PROFILES):
            demand = fg.fa.exam(seed, profile)
            for c in fg.notices(seed, profile, p, state):
                truth = fg.draw(seed, profile, p, c)[0]
                n = demand[fg.fa.turn_of(c.cue)][c.key]
                v,k,price,t = sample(seed,len(inputs),truth,weak)
                inputs.append((p,c,v,k,price,truth,n,t))
                cases.append([3*g+j, int(truth), n])
        if p.pack() != raw:
            raise ArithmeticError('council changed')
    return inputs, cases


def run(seeds=SEEDS):
    history = {s:{'value':[], 'conflict':[]} for s in ('fixed', 'rename')}
    series = {s:[] for s in history}
    quality, identity = Random('fs-quality'), Random('fs-identity')
    weak = epoch = 0
    rows, memory = [], None
    for seed in seeds:
        weak ^= quality.random() < .23
        epoch += int(identity.random() < .16)
        inputs, cases = examples(seed, weak)
        if memory is None and inputs:
            memory = storage(*inputs[0][:2])
        for s in series:
            second = f'new{epoch}' if s=='rename' and epoch else 'second'
            series[s].append(batch(inputs, ('first',second), history[s]))
        rows.append([seed,weak,epoch,cases])
    summary = {k:summarize(v) for k,v in series.items()}
    return dict(schema='vw-fs-1', published=0, rows=rows, series=series, summary=summary,
                storage=memory, passed=all(v['passed'] for v in summary.values()) and memory['passed'])


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] in ('--open', '--crash'):
        print(encode(probe(Path(sys.argv[2]), sys.argv[1]=='--crash')).decode())
    elif len(sys.argv) == 1:
        print(encode(run()).decode())
    else:
        raise SystemExit('unexpected arguments')
