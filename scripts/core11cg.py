"""Reproduce the published CB weights, transplant, and compare on unseen routes."""
import argparse
from base64 import b64decode, b64encode
from hashlib import sha256
import json
import re
from pathlib import Path
import subprocess
import sys
import tempfile
from time import perf_counter, process_time_ns

import numpy as np

import chain11cb as cb
from vibeweights import core11cg as cg
from vibeweights.campus11au import Learner

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / 'docs/evidence/pt11/chain11cb/chain.json'
EVIDENCE = ROOT / 'docs/evidence/pt11/core11cg/core.json'
EXAMPLE = 'c1faffcfeedae382b9dc4866ad5adede47bd8c89c355c5835d57fb7ff82450c7'
LENGTHS = (34, 55, 89)
ARMS = ('transfer', 'none', 'swapped', 'full', 'table', 'local', 'no_vehicle', 'no_switch')
TO_POSITION = np.argsort(cg.POSITION)
TO_SWITCH = np.argsort(cg.SWITCH)


def reference(path=REFERENCE):
    results = json.loads(path.read_bytes())['results']
    rows = [r for seed in cb.SEEDS for r in results[str(seed)]['rows']]
    if [r['seed'] for r in rows] != [base+i for base in cb.SEEDS for i in range(10)]:
        raise ValueError('incomplete CB reference')
    return {r['seed']: r['model'] for r in rows}


def reconstruct(seed):
    groups, old, updated = cb.world(seed)
    p, a, b = [groups[k] for k in 'PAB']
    base = cb.train(cb.lessons(np.r_[p, a], old, generic=True), seed)
    left = cb.train(cb.lessons(a, updated), seed+1, start=base, subset=a)
    right = cb.train(cb.lessons(b, updated), seed+2, start=base, subset=b)
    return cb.apply(base, cb.packet(base, left, a), cb.packet(base, right, b))


def private_world(seed):
    rng = np.random.default_rng(seed+900000)
    return rng.permutation(np.arange(32) % 4), rng.permutation(np.arange(32) % 2)


def learn_facts(seed, positions, switches):
    model = Learner(64, 4, seed+910000, hidden=24)
    x = np.eye(64)
    labels = np.r_[TO_POSITION[positions], TO_SWITCH[switches]]
    for _ in range(160):
        model.learn(x, labels)
    return tuple(model.w)


def queries(seed):
    rng = np.random.default_rng(seed+920000)
    for length in LENGTHS:
        routes = rng.integers(32, size=(32, length))
        yield np.repeat(np.arange(32), 32), np.tile(routes, (32, 1))


def oracle(positions, switches, vehicles, routes):
    state = positions[vehicles]
    trace = []
    for ids in routes.T:
        rotate = switches[ids] == 0
        state = np.where(rotate, (state+1) % 4, np.where(state < 2, 1-state, state))
        trace.append(TO_POSITION[state])
    return np.stack(trace, axis=1)


def teach(seed, state, op, labels):
    model = Learner(6, 4, seed+930000)
    x = np.c_[np.eye(4)[state], np.eye(2)[op]]
    for _ in range(160):
        model.learn(x, labels)
    return tuple(model.w)


def isolated(model, source, tasks):
    with tempfile.TemporaryDirectory() as name:
        work = Path(name)
        (work/'recipient.cg').write_bytes(model)
        (work/'infer.py').write_bytes(Path(cg.__file__).read_bytes())
        payload = json.dumps([(v.tolist(), r.tolist()) for v, r in tasks])
        run = subprocess.run([sys.executable, '-I', 'infer.py', 'recipient.cg', source],
                             cwd=work, input=payload, text=True, capture_output=True, timeout=60)
        if run.returncode:
            raise RuntimeError(run.stderr)
        result = json.loads(run.stdout)
        if result['sha256'] != sha256(model).hexdigest():
            raise ValueError('different recipient after restart')
        return result


def line(seed, source, samples=None):
    times = {}

    def timed(key, function, *args):
        t = process_time_ns()
        value = function(*args)
        times[key] = times.get(key, 0) + process_time_ns() - t
        return value

    positions, switches = private_world(seed)
    facts = timed('facts', learn_facts, seed, positions, switches)
    known = cg.recall(facts)
    baseline = cg.weights(facts, cg.FACTS)
    donor = timed('reconstruct', reconstruct, seed)
    kernel = timed('extract', cg.extract, donor, source)
    digest = sha256(kernel).hexdigest()
    if seed == 32800 and samples is not None:
        if digest != EXAMPLE:
            raise ValueError('different example kernel')
        samples['kernel32800'] = b64encode(kernel).decode('ascii')
    model = timed('import', cg.assimilate, facts, kernel, source, digest)
    restored, core = cg.load(model, source)
    if baseline != cg.weights(restored, cg.FACTS):
        raise AssertionError('private weights changed')
    tasks = list(queries(seed))
    restarted = isolated(model, source, tasks)
    after = np.concatenate(restarted['facts'])
    before = np.concatenate(known)
    target = np.r_[TO_POSITION[positions], TO_SWITCH[switches]]
    times['transfer'] = sum(t for t, _ in restarted['outputs'])

    original = cb.Network(donor)

    def full(s, o):
        return TO_POSITION[original.step(np.full(len(s), -1), cg.POSITION[s], cg.SWITCH[o])]

    state, op = np.indices((4, 2)).reshape(2, -1)
    labels = full(state, op)
    gold = TO_POSITION[cb.OPERATIONS[cg.SWITCH[op], cg.POSITION[state]]]
    check = cg.transition(core, state, op)
    local = timed('learn', teach, seed, state, op, labels)
    table = timed('tabulate', lambda: labels.astype(np.int8).reshape(4, 2))
    switched = (core[0][[0, 1, 2, 3, 5, 4]], *core[1:])

    def step(s, o):
        return cg.transition(core, s, o)

    controls = {
        'none': (known, lambda s, o: s),
        'swapped': (known, lambda s, o: cg.transition(switched, s, o)),
        'full': (known, full),
        'table': (known, lambda s, o: table[s, o]),
        'local': (known, lambda s, o: cg.transition(local, s, o)),
        'no_vehicle': ((np.zeros_like(known[0]), known[1]), step),
        'no_switch': ((known[0], np.zeros_like(known[1])), step),
    }
    scores = {}
    for (vehicles, routes), (_, predicted) in zip(tasks, restarted['outputs'], strict=True):
        moves = switches[routes[:32]]
        if (len(np.unique(moves, axis=0)) != 32 or (moves.min(1) == moves.max(1)).any()):
            raise AssertionError('not distinct mixed sequences')
        truth = oracle(positions, switches, vehicles, routes)
        runs = {'transfer': np.asarray(predicted)}
        for name, (inputs, predict) in controls.items():
            runs[name] = timed(name, cg.follow, inputs, vehicles, routes, predict)
        if any(run.shape != truth.shape for run in runs.values()):
            raise ValueError('incomplete trajectory')
        scores[str(routes.shape[1])] = {
            k: [int((v == truth).all(1).sum()), int((v[:, -1] == truth[:, -1]).sum())]
            for k, v in runs.items()}
    return dict(seed=seed, source=source, kernel=digest, model=restarted['sha256'],
                bytes=dict(source=len(cg.weights(donor, cg.SOURCE)), kernel=len(kernel),
                           facts=len(baseline), model=len(model), table=table.nbytes),
                retained=int((before == after).sum()), correct=int((after == target).sum()),
                rollback=sha256(baseline).hexdigest(),
                transitions=int(((labels == check) & (check == gold)).sum()),
                cpu_ns=times, scores=scores)


def validate_row(row):
    required = {'seed', 'source', 'kernel', 'model', 'rollback', 'bytes', 'retained',
                'correct', 'transitions', 'cpu_ns', 'scores'}
    if not isinstance(row, dict) or set(row) != required or type(row['seed']) is not int:
        raise ValueError('incomplete trial')
    for key in ('source', 'kernel', 'model', 'rollback'):
        if not isinstance(row[key], str) or not re.fullmatch('[0-9a-f]{64}', row[key]):
            raise ValueError('invalid digest')
    for key, limit in [('retained', 64), ('correct', 64), ('transitions', 8)]:
        if type(row[key]) is not int or not 0 <= row[key] <= limit:
            raise ValueError('invalid trial count')
    if row['bytes'] != dict(source=30240, kernel=5732, facts=13280, model=19012, table=8):
        raise ValueError('invalid model sizes')
    timers = set(ARMS) | {'facts', 'reconstruct', 'extract', 'import', 'learn', 'tabulate'}
    times = row['cpu_ns']
    if (not isinstance(times, dict) or set(times) != timers or
            any(type(t) is not int or t < 0 for t in times.values())):
        raise ValueError('incomplete timings')
    scores = row['scores']
    if not isinstance(scores, dict) or set(scores) != set(map(str, LENGTHS)):
        raise ValueError('incomplete lengths')
    for block in scores.values():
        if not isinstance(block, dict) or set(block) != set(ARMS):
            raise ValueError('incomplete controls')
        for pair in block.values():
            if (not isinstance(pair, list) or len(pair) != 2 or any(type(v) is not int for v in pair)
                    or not 0 <= pair[0] <= pair[1] <= 1024):
                raise ValueError('invalid trajectory counts')


def summary(rows, base):
    for row in rows:
        validate_row(row)
    if [r['seed'] for r in rows] != list(range(base, base+10)):
        raise ValueError('incomplete series')
    totals = {str(n): {a: [sum(r['scores'][str(n)][a][i] for r in rows) for i in range(2)]
                       for a in ARMS} for n in LENGTHS}
    criteria = dict(
        protected=all(r['retained'] == r['correct'] == 64 for r in rows),
        steps=all(r['transitions'] == 8 for r in rows),
        traces=all(t['transfer'][0] >= 9728 for t in totals.values()),
        effects=all(t['transfer'][1]-t[a][1] >= 5120 for t in totals.values()
                    for a in ('none', 'swapped', 'no_vehicle', 'no_switch')))
    return dict(criteria=criteria, passed=all(criteria.values()), totals=totals, rows=rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--example', action='store_true', help='reuse saved 32800 without CB training')
    mode.add_argument('--export', type=int, help='CB seed for single kernel and model export')
    args = parser.parse_args()
    if args.out.exists():
        parser.error('output already exists')
    source = reference()
    if args.example or args.export is not None:
        seed = 32800 if args.example else args.export
        if seed not in source:
            parser.error('unknown CB seed')
        if args.example:
            kernel = b64decode(json.loads(EVIDENCE.read_bytes())['kernel32800'], validate=True)
            if sha256(kernel).hexdigest() != EXAMPLE:
                raise ValueError('corrupt saved example')
        else:
            kernel = cg.extract(reconstruct(seed), source[seed])
        facts = learn_facts(seed, *private_world(seed))
        model = cg.assimilate(facts, kernel, source[seed], sha256(kernel).hexdigest())
        vehicles, routes = next(queries(seed))
        actual = cg.predict(model, source[seed], vehicles, routes)
        if not np.array_equal(actual, oracle(*private_world(seed), vehicles, routes)):
            raise ValueError('failed export check')
        args.out.mkdir(parents=True)
        for name, blob in [('kernel.cg', kernel), ('recipient.cg', model)]:
            (args.out/name).write_bytes(blob)
            print(name, sha256(blob).hexdigest())
        print('source', source[seed])
        return
    start = perf_counter()
    reports, samples = {}, {}
    for base in cb.SEEDS:
        reports[base] = summary([line(s, source[s], samples) for s in range(base, base+10)], base)
        print(base, reports[base]['criteria'], flush=True)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('x') as out:
        json.dump(dict(**samples, results=reports, seconds=perf_counter()-start, python=sys.version.split()[0],
                       numpy=np.__version__, reference=sha256(REFERENCE.read_bytes()).hexdigest()),
                  out, separators=(',', ':'), allow_nan=False)
        out.write('\n')


if __name__ == '__main__':
    main()
