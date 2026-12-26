"""Fixed training sequence with per-head BV checks and isolated final inference."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from time import perf_counter, process_time_ns

import numpy as np
import lineage11bq as lab
from vibeweights import team11bw as team
from vibeweights.routing11bt import fit, bind

SEEDS = (27780, 77780)
ARMS = ('frozen', 'bo', 'bias', 'fallback', 'team')


def restart(files, x):
    code = """
import sys
sys.path.insert(0,'.')
from pathlib import Path
from team11bw import Team, Population
import numpy as np
x=np.frombuffer(sys.stdin.buffer.read(),'<f8').reshape(-1,480)
for name in ('frozen','bo'):
    p=Population.decode(Path(name).read_bytes())
    y,keys=p.predict(x)
    order=(None,*p.keys)
    owner=[order.index(k) for k in keys]
    sys.stdout.buffer.write(np.column_stack((y,owner)).astype('<f4').tobytes())
for name in ('bias','fallback','team'):
    g=Team(Path('team' if name=='fallback' else name).read_bytes())
    y,owner=g.predict(x,next_allowed=name!='fallback')
    sys.stdout.buffer.write(np.column_stack((y,owner)).astype('<f4').tobytes())
"""
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for name in ('team11bw', 'routing11bt', 'population11bn', 'expert11bn', 'sensor11bm', 'crossmodal11bm'):
            shutil.copyfile(Path(team.__file__).with_name(name+'.py'), folder/(name+'.py'))
        for name, blob in files.items():
            (folder/name).write_bytes(blob)
        r = subprocess.run([sys.executable, '-IB', '-c', code], cwd=folder, capture_output=True,
                           input=x.astype('<f8').tobytes(), check=True, timeout=30)
        return np.frombuffer(r.stdout, '<f4').reshape(5, len(x), 11)


def heads(x, base, reserve, voice, *, upgrade=False):
    a, y = lab.samples(x, [voice], 0, 20)
    order = np.arange(200).reshape(10, 20).T.ravel()
    gate = lab.boundary(a, reserve[:200])
    g = lab.shifted(lab.Specialist(base, base, gate), lab.reserve_threshold(a, reserve)).gate
    calibration = x[voice][:, [20, 23, 26, 29]].reshape(40, 480)
    params = {name: fit(name, a[order[:160]], calibration, g, shrink=True)
              for name in ('bias', 'full')}
    start = base
    choices = (order[:40], order[40:]) if upgrade else (order,)
    for subset in choices:
        start, _ = lab.instructed(start, a[subset], y[subset])
        head = lab.Specialist(base, start, g)
        one = lab.Population(base)
        one.add(head)
        yield head, {m: bind(m, one.encode(), payload) for m, payload in params.items()}


def build(root, members):
    p = lab.Population.decode(root)
    rules = {p.add(head): bound for head, bound in members}
    return p, {arm: team.encode(p.encode(), {k: d[mode] for k, d in rules.items()})
               for arm, mode in (('bias', 'bias'), ('team', 'full'))}


def evaluate(root, members, exam, labels, masks, isolated=False):
    p, files = build(root, members)
    check = restart(dict(files, frozen=root, bo=p.encode()), exam) if isolated else None
    good = {}
    owners = {}
    stats = {}
    for i, arm in enumerate(ARMS):
        if arm in ('team', 'bias', 'fallback'):
            reader = team.Team(files['bias' if arm == 'bias' else 'team'])
        start = process_time_ns()
        if arm == 'frozen':
            scores = p.base.scores(exam)
            owners[arm] = np.zeros(len(exam), int)
        elif arm == 'bo':
            scores, keys = p.predict(exam)
            positions = (None, *p.keys)
            owners[arm] = [positions.index(k) for k in keys]
        else:
            scores, owners[arm] = reader.predict(exam, next_allowed=arm != 'fallback')
        cost = process_time_ns()-start
        if isolated and not np.array_equal(check[i], np.column_stack((scores, owners[arm]))):
            raise AssertionError('restart drift')
        hits = scores.argmax(1) == labels
        good[arm] = hits
        ref = good['frozen']
        stats[arm] = dict(cpu_ns=cost, counts={
            name: [int((hits & mask).sum()), int((hits & ~ref & mask).sum()),
                   int((~hits & ref & mask).sum())] for name, mask in masks.items()})
    reroute = owners['team'] != owners['fallback']
    if (owners['fallback'][reroute].any() or not owners['team'][reroute].all()
            or np.any((good['team'] != good['fallback']) & ~reroute)):
        raise AssertionError('unexpected replacement owner')
    deltas = {arm: [int((good['team'] & ~good[arm]).sum()), int((~good['team'] & good[arm]).sum())]
              for arm in ('bo', 'fallback', 'bias')}
    result = dict(arms=stats, rerouted=int(reroute.sum()), deltas=deltas,
                sizes={a: len(f) for a, f in files.items()}, sha256=sha256(files['team']).hexdigest())
    return (result, files) if isolated else result


def line(x, old, seed):
    rng = np.random.default_rng(seed)
    voices = rng.permutation(sorted(set(range(6))-set(old))).tolist()
    reserve = rng.permutation(lab.samples(x, old, 30, 40)[0])[:250]
    root = lab.founder(lab.samples(x, old, 0, 30), seed, rng)
    base = lab.Population.decode(root).base
    first, revised = heads(x, base, reserve, voices[0], upgrade=True)
    prior, = heads(x, base, reserve, voices[1])
    bx, by = lab.samples(x, [voices[2]], 30, 50)
    early = [evaluate(root, [head, prior], bx, by, {'unknown': np.ones(len(by), bool)})
             for head in (first, revised)]
    later, = heads(x, base, reserve, voices[2])
    a, b = lab.samples(x, old, 40, 50), lab.samples(x, voices, 30, 50)
    order = rng.permutation(900)
    exam = np.vstack((a[0], b[0]))[order]
    labels = np.r_[a[1], b[1]][order]
    end, current = evaluate(root, [revised, prior, later], exam, labels,
                   dict(old=order < 300, new=order >= 300), isolated=True)
    # Start with exactly the bytes the isolated reader received. Retain the
    # installed C and B weights and detectors rather than reconstructing them.
    _, control = build(root, [first, prior, later])
    revised_solo = build(root, [revised])[0].encode()
    for arm, mode in (('bias', 'bias'), ('team', 'full')):
        loaded = team.Team(current[arm])
        p = lab.Population.decode(loaded.group.encode())
        saved = {}
        for key in p.keys:
            record = team.solo(p, key)
            if record == revised_solo:
                p.forget(key)
            else:
                saved[key] = loaded.detectors[key]
        if len(saved) != 2:
            raise AssertionError('incorrect revision')
        saved[p.add(first[0])] = first[1][mode]
        if team.encode(p.encode(), saved) != control[arm]:
            raise AssertionError('other members changed')
    return dict(seed=seed, old=old, voices=voices, early=early, end=end,
                restored=sha256(control['team']).hexdigest())


def summarize(rows, base):
    if [(r['seed'], tuple(r['old'])) for r in rows] != [(base+i, s) for i, s in enumerate(lab.SPLITS)]:
        raise ValueError('incomplete membership study')
    out = {}
    for arm in ARMS:
        def total(data, part):
            return [sum(r['arms'][arm]['counts'][part][i] for r in data) for i in range(3)]
        prior = [total([r['early'][j] for r in rows], 'unknown') for j in (0, 1)]
        out[arm] = dict(early=prior, **{part: total([r['end'] for r in rows], part) for part in ('old', 'new')})
    t = out['team']
    gain = out['bo']['new'][0] - out['frozen']['new'][0]
    passed = (gain > 0 and t['early'][1][2] <= 20 and t['old'][2] <= 15
              and 5*(t['new'][0]-out['frozen']['new'][0]) >= 4*gain)
    def correct(arm):
        return out[arm]['old'][0]+out[arm]['new'][0]
    return dict(passed=passed, better=passed and correct('team') > max(map(correct, ('bias','fallback'))),
                totals=out, rows=rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', type=Path, default=Path('data'))
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    start = perf_counter()
    x, _ = lab.bn.material(args.data)
    results = {}
    for seed in SEEDS:
        rows = [line(x, old, seed+i) for i, old in enumerate(lab.SPLITS)]
        results[seed] = summarize(rows, seed)
        print(seed, results[seed]['passed'], results[seed]['better'], results[seed]['totals'], flush=True)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('x') as out:
        json.dump(dict(results=results, seconds=perf_counter()-start), out, separators=(',', ':'), allow_nan=False)
        out.write('\n')
